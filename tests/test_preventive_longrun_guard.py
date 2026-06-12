from heitang_governance.guards.longrun_guard import ALWAYS_FORBIDDEN_AUTO_ACTIONS, classify_interruption, longrun_plan


def test_quota_exhausted_waits_for_resume():
    assert classify_interruption("quota_exhausted")["status"] == "wait_resume"


def test_connection_error_is_resumable():
    assert classify_interruption("transient_connection_error")["resumable"] is True


def test_auto_approve_default_false():
    assert longrun_plan()["auto_approve_requests"] is False


def test_high_risk_actions_never_auto_approved():
    assert "git_push" in ALWAYS_FORBIDDEN_AUTO_ACTIONS
    assert "call_external_api" in ALWAYS_FORBIDDEN_AUTO_ACTIONS
    assert "modify_forbidden_path" in ALWAYS_FORBIDDEN_AUTO_ACTIONS
