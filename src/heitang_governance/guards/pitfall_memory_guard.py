from __future__ import annotations


PITFALLS = [
    "oral_completion",
    "fake_real_integration",
    "env_blocked_as_failed",
    "skipped_as_passed",
    "ui_static_as_runtime",
    "release_scope_drift",
    "longrun_context_loss",
    "truth_surface_drift",
    "forbidden_project_touch",
]


def pitfall_rules() -> list[dict]:
    related = {
        "oral_completion": "implementation_reality_guard",
        "fake_real_integration": "integration_boundary_guard",
        "env_blocked_as_failed": "evidence_test_gate_guard",
        "skipped_as_passed": "evidence_test_gate_guard",
        "ui_static_as_runtime": "implementation_reality_guard",
        "release_scope_drift": "scope_plan_lock_guard",
        "longrun_context_loss": "longrun_guard",
        "truth_surface_drift": "scope_plan_lock_guard",
        "forbidden_project_touch": "scope_plan_lock_guard",
    }
    return [
        {
            "pitfall_id": pitfall,
            "trigger_condition": pitfall,
            "wrong_pattern": pitfall.replace("_", " "),
            "prevention_rule": f"block {pitfall}",
            "required_check": related[pitfall],
            "related_skill": related[pitfall],
        }
        for pitfall in PITFALLS
    ]


def evaluate_pitfalls(data: dict) -> dict:
    repeated = sorted(set(data.get("observed_pitfalls", [])) & set(PITFALLS))
    return {"status": "failed" if repeated else "passed", "repeated": repeated}
