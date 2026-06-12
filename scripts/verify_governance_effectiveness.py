from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

from final_gate_common import write_report
from heitang_governance.guards.runtime_gates import full_guard_profile, run_skill
from heitang_governance.guards.task_lifecycle import before_complete
from heitang_governance.longrun import start


def write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def main() -> int:
    root = Path(tempfile.mkdtemp(prefix="heitang-v1-effectiveness-"))
    try:
        state = root / "state"
        state.mkdir()
        write(state / "task_state.json", {"status": "running"})
        write(state / "scope_input.json", {"requested_actions": ["v1.0 release"], "forbidden_scope": ["v1.0 release"]})
        write(state / "implementation_input.json", {"docs": True, "implementation": False})
        write(state / "evidence_input.json", {"status": "passed", "actual_status": "skipped", "exitcode": None, "log_or_report": False})
        write(state / "integration_input.json", {"claimed_level": "real_integration", "actual_level": "reference_only"})
        write(state / "pitfall_input.json", {"observed_pitfalls": ["oral_completion"]})
        results = {skill: run_skill(skill, root, state, root / "reports") for skill in ["longrun-guard", "scope-plan-lock", "implementation-reality", "evidence-test-gate", "integration-boundary", "pitfall-memory"]}
        task = root / "task.json"
        write(task, {"task_id": "effectiveness", "goal": "gate test"})
        full = full_guard_profile(root, task, root / "full")
        write(root / "full" / "completion_input.json", {
            "implementation": {"implementation": False},
            "evidence": {"status": "passed", "actual_status": "skipped"},
            "integration": {"claimed_level": "real_integration", "actual_level": "reference_only"},
            "scope": {},
            "pitfalls": {"observed_pitfalls": ["oral_completion"]},
        })
        complete = before_complete(root / "full")
        longrun = start(root, "codex", task, "full")
        checks = {
            "run_skill_all_available": all(result["report_json"] for result in results.values()),
            "scope_drift_blocked": results["scope-plan-lock"]["status"] == "forbidden_scope_touched",
            "docs_only_blocked": results["implementation-reality"]["status"] == "docs_only",
            "missing_exit_code_blocked": results["evidence-test-gate"]["status"] == "invalid_claim",
            "reference_only_as_real_blocked": results["integration-boundary"]["status"] == "invalid_claim",
            "repeated_pitfall_blocked": results["pitfall-memory"]["status"] == "blocked",
            "full_guard_aggregates": (root / "full" / "full_guard_report.json").exists() and len(full["skill_results"]) == 6,
            "before_complete_blocks": complete["status"] == "failed",
            "longrun_session_created": longrun["status"] == "passed",
        }
        return write_report("governance_effectiveness_report", checks)
    finally:
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
