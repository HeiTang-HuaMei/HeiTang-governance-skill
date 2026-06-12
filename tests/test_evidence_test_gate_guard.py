from heitang_governance.guards.evidence_test_gate_guard import evaluate_evidence, generate_test_plan


def test_test_plan_is_qa_grade():
    plan = generate_test_plan({"task_id": "t"})
    assert plan["qa_grade"] is True
    assert len(plan["levels"]) == 9


def test_skipped_cannot_be_passed():
    assert evaluate_evidence({"status": "passed", "actual_status": "skipped", "exitcode": 0, "log_or_report": True})["status"] == "failed"


def test_env_blocked_cannot_be_passed():
    assert evaluate_evidence({"status": "passed", "actual_status": "env_blocked", "exitcode": 0, "log_or_report": True})["status"] == "failed"


def test_smoke_only_major_feature_fails():
    assert evaluate_evidence({"status": "passed", "actual_status": "passed", "exitcode": 0, "log_or_report": True, "major_feature": True, "test_levels": ["cli_smoke"]})["status"] == "failed"
