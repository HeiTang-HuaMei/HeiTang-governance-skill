from __future__ import annotations

import json
from pathlib import Path

from .evidence_test_gate_guard import TEST_LEVELS, evaluate_evidence, generate_test_plan
from .implementation_reality_guard import REQUIRED_REALITY, evaluate_implementation
from .integration_boundary_guard import evaluate_integration
from .longrun_guard import classify_interruption, longrun_plan
from .pitfall_memory_guard import evaluate_pitfalls, pitfall_rules
from .scope_plan_lock_guard import evaluate_scope, scope_lock


SKILL_ALIASES = {
    "longrun-guard": "longrun_guard",
    "scope-plan-lock": "scope_plan_lock",
    "implementation-reality": "implementation_reality",
    "evidence-test-gate": "evidence_test_gate",
    "integration-boundary": "integration_boundary",
    "pitfall-memory": "pitfall_memory",
}


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _write_md(path: Path, title: str, report: dict) -> None:
    lines = [f"# {title}", "", f"Status: `{report['status']}`"]
    for item in report.get("errors", []) + report.get("warnings", []):
        lines.append(f"- {item}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _task_state(task_state: Path) -> dict:
    return _read_json(Path(task_state) / "task_state.json")


def run_skill(skill: str, target: Path, task_state: Path, output: Path) -> dict:
    normalized = SKILL_ALIASES.get(skill)
    if not normalized:
        return {"status": "invalid_claim", "errors": [f"unknown skill: {skill}"]}
    output.mkdir(parents=True, exist_ok=True)
    handlers = {
        "longrun_guard": _run_longrun,
        "scope_plan_lock": _run_scope,
        "implementation_reality": _run_implementation,
        "evidence_test_gate": _run_evidence,
        "integration_boundary": _run_integration,
        "pitfall_memory": _run_pitfall,
    }
    report = handlers[normalized](Path(target), Path(task_state))
    json_name = f"{normalized}_report.json"
    md_name = f"{normalized}_report.md"
    _write_json(output / json_name, report)
    _write_md(output / md_name, normalized.replace("_", " ").title(), report)
    return report | {"report_json": str(output / json_name), "report_md": str(output / md_name)}


def _run_longrun(target: Path, task_state: Path) -> dict:
    state = _task_state(task_state)
    current = state.get("interruption_status") or state.get("status") or "running"
    classified = classify_interruption(current)
    errors = []
    if current in {"quota_exhausted", "rate_limited", "request_overloaded", "transient_connection_error"}:
        errors.append("longrun state is unresolved and must resume before completion")
    return {"status": "needs_fix" if errors else "passed", "skill": "longrun_guard", "runtime_status": classified, "policy": longrun_plan(), "errors": errors, "warnings": []}


def _run_scope(target: Path, task_state: Path) -> dict:
    data = _read_json(task_state / "scope_input.json")
    result = evaluate_scope(data)
    errors = result.get("violations", [])
    status = "passed" if not errors else ("forbidden_scope_touched" if any("forbidden" in e for e in errors) else "scope_drift")
    lock = scope_lock(data)
    return {"status": status, "skill": "scope_plan_lock_guard", "scope_lock": lock, "errors": errors, "warnings": []}


def _run_implementation(target: Path, task_state: Path) -> dict:
    data = _read_json(task_state / "implementation_input.json")
    if not data:
        data = {name: (target / name).exists() for name in REQUIRED_REALITY}
    result = evaluate_implementation(data)
    missing = result.get("missing", [])
    if not data.get("implementation") and data.get("docs"):
        status = "docs_only"
    elif data.get("ui") and not data.get("runtime_evidence"):
        status = "ui_only"
    elif missing:
        status = "missing_runtime" if "runtime_evidence" in missing else "partial_implementation"
    else:
        status = "real_implementation"
    errors = [f"missing {item}" for item in missing]
    return {"status": "passed" if status == "real_implementation" else status, "classification": status, "skill": "implementation_reality_guard", "errors": errors, "warnings": []}


def _run_evidence(target: Path, task_state: Path) -> dict:
    data = _read_json(task_state / "evidence_input.json")
    if not data:
        data = {"status": "failed", "exitcode": None, "log_or_report": False}
    result = evaluate_evidence(data)
    errors = result.get("errors", [])
    status = "passed" if not errors else "invalid_claim"
    return {"status": status, "skill": "evidence_test_gate_guard", "test_levels": TEST_LEVELS, "errors": errors, "warnings": []}


def _run_integration(target: Path, task_state: Path) -> dict:
    data = _read_json(task_state / "integration_input.json")
    if not data:
        data = {"claimed_level": "reference_only", "actual_level": "reference_only"}
    result = evaluate_integration(data)
    errors = result.get("errors", [])
    return {"status": "passed" if not errors else "invalid_claim", "skill": "integration_boundary_guard", "integration_level": data.get("actual_level"), "errors": errors, "warnings": []}


def _run_pitfall(target: Path, task_state: Path) -> dict:
    data = _read_json(task_state / "pitfall_input.json")
    result = evaluate_pitfalls(data)
    repeated = result.get("repeated", [])
    loaded = pitfall_rules()
    return {"status": "passed" if not repeated else "blocked", "skill": "pitfall_memory_guard", "loaded_pitfalls": loaded, "errors": [f"repeated pitfall: {item}" for item in repeated], "warnings": []}


def plan_tests(target: Path, change_manifest: Path, output: Path) -> dict:
    task = _read_json(change_manifest)
    plan = generate_test_plan(task)
    _write_json(output / "test_plan.json", plan)
    _write_md(output / "test_plan.md", "QA-grade Test Plan", {"status": "passed", "errors": [], "warnings": []})
    return {"status": "passed", "output": str(output), "levels": TEST_LEVELS}


def full_guard_profile(target: Path, task_file: Path, output: Path) -> dict:
    from .task_lifecycle import prepare_task

    prepare_task("full", task_file, output)
    skill_dir = output / "skill_results"
    results = {}
    for skill in SKILL_ALIASES:
        results[skill] = run_skill(skill, target, output, skill_dir)
    blocking = [name for name, report in results.items() if report["status"] not in {"passed", "real_implementation"}]
    status = "passed" if not blocking else "needs_fix"
    report = {"status": status, "blocking_skills": blocking, "skill_results": results}
    _write_json(output / "full_guard_report.json", report)
    _write_md(output / "full_guard_report.md", "Full Guard Report", report | {"errors": blocking, "warnings": []})
    return report
