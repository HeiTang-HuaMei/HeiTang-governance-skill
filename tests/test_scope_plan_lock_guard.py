from heitang_governance.guards.scope_plan_lock_guard import evaluate_scope


def test_release_scope_drift_blocked():
    result = evaluate_scope({"requested_actions": ["release"], "forbidden_scope": ["release"]})
    assert result["status"] == "failed"


def test_forbidden_project_touch_blocked():
    result = evaluate_scope({"target_project": "Project_01", "forbidden_projects": ["Project_01"]})
    assert result["status"] == "failed"
