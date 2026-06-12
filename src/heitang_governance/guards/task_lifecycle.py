from __future__ import annotations

import json
import time
from pathlib import Path

from .evidence_test_gate_guard import evaluate_evidence, generate_test_plan
from .guard_profile import get_profile
from .implementation_reality_guard import evaluate_implementation
from .integration_boundary_guard import evaluate_integration
from .longrun_guard import classify_interruption, longrun_plan
from .pitfall_memory_guard import evaluate_pitfalls, pitfall_rules
from .scope_plan_lock_guard import evaluate_scope, scope_lock


def _read(path: Path) -> dict:
    text = Path(path).read_text(encoding="utf-8").strip()
    if text.startswith("{"):
        return json.loads(text)
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        return json.loads(text[start : end + 1])
    return {"task_id": Path(path).stem, "goal": text}


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def prepare_task(profile_id: str, task_file: Path, output: Path) -> dict:
    task = _read(task_file)
    profile = get_profile(profile_id)
    if profile["status"] != "passed":
        return profile
    output = Path(output)
    guard = {
        "task_id": task.get("task_id", "task"),
        "goal": task.get("goal", ""),
        "boundaries": task.get("boundaries", []),
        "forbidden_actions": task.get("forbidden_actions", []),
        "enabled_skills": profile["enabled_skills"],
        "high_risks": task.get("high_risks", []),
        "required_evidence": task.get("required_evidence", ["implementation", "tests", "exitcode", "log_or_report"]),
        "completion_definition": task.get("completion_definition", []),
        "scope_lock": scope_lock(task),
        "longrun": longrun_plan(),
        "prepared_at": int(time.time()),
    }
    test_plan = generate_test_plan(task)
    _write_json(output / "task_guard.json", guard)
    _write(output / "task_guard.md", f"# Task Guard\n\nGoal: {guard['goal']}\n\nProfile: `full`\n")
    _write(output / "required_evidence.md", "\n".join(["# Required Evidence", *[f"- {item}" for item in guard["required_evidence"]]]) + "\n")
    _write(output / "forbidden_actions.md", "\n".join(["# Forbidden Actions", *[f"- {item}" for item in guard["forbidden_actions"]]]) + "\n")
    _write(output / "completion_definition.md", "\n".join(["# Completion Definition", *[f"- {item}" for item in guard["completion_definition"]]]) + "\n")
    _write_json(output / "test_plan.json", test_plan)
    _write(output / "test_plan.md", "\n".join(["# QA-grade Test Plan", *[f"- {item['level']}" for item in test_plan["levels"]]]) + "\n")
    _write(output / "pitfall_rules.md", "\n".join(["# Pitfall Rules", *[f"- {item['pitfall_id']}" for item in pitfall_rules()]]) + "\n")
    _write(output / "resume_protocol.md", "# Resume Protocol\n\nResume from checkpoint, evidence paths, and next_action. Do not treat rate limits as code failures.\n")
    _write_json(output / "task_state.json", {"stage": "prepare", "completed": [], "pending": ["implementation"], "evidence_paths": [], "next_action": "start implementation", "interruption_status": "running"})
    return {"status": "passed", "output": str(output), "profile": profile_id}


def checkpoint_task(task_state: Path, stage: str) -> dict:
    task_state = Path(task_state)
    state_path = task_state / "task_state.json"
    state = _read(state_path)
    interruption = state.get("interruption_status", "running")
    classified = classify_interruption(interruption)
    checkpoint = {
        "stage": stage,
        "completed": state.get("completed", []),
        "pending": state.get("pending", []),
        "evidence_paths": state.get("evidence_paths", []),
        "next_action": state.get("next_action", ""),
        "interruption_status": interruption,
        "resume_status": classified,
        "checkpointed_at": int(time.time()),
    }
    state["stage"] = stage
    state["resume_status"] = classified["status"]
    _write_json(state_path, state)
    _write_json(task_state / "checkpoint.json", checkpoint)
    _write(task_state / "checkpoint.md", f"# Checkpoint\n\nStage: `{stage}`\n")
    _write(task_state / "next_action.md", f"# Next Action\n\n{checkpoint['next_action']}\n")
    _write(task_state / "resume_status.md", f"# Resume Status\n\n`{classified['status']}`\n")
    return {"status": "passed", "checkpoint": checkpoint}


def before_complete(task_state: Path) -> dict:
    task_state = Path(task_state)
    completion = _read(task_state / "completion_input.json")
    checks = {
        "implementation_reality": evaluate_implementation(completion.get("implementation", {})),
        "evidence_test_gate": evaluate_evidence(completion.get("evidence", {})),
        "integration_boundary": evaluate_integration(completion.get("integration", {})),
        "scope_plan_lock": evaluate_scope(completion.get("scope", {})),
        "pitfall_memory": evaluate_pitfalls(completion.get("pitfalls", {})),
    }
    blocking = [name for name, result in checks.items() if result["status"] != "passed"]
    result = {
        "status": "passed" if not blocking else "failed",
        "blocking_checks": blocking,
        "checks": checks,
        "allowed_claims": ["completed", "passed", "accepted", "real_integration", "ready"] if not blocking else [],
    }
    _write_json(task_state / "before_complete_report.json", result)
    _write(task_state / "before_complete_report.md", f"# Before Complete Report\n\nStatus: `{result['status']}`\n\nBlocking: {', '.join(blocking) or 'none'}\n")
    return result
