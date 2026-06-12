from heitang_governance.guards.longrun_guard import classify_interruption


def test_quota_and_connection_resume_policies():
    assert classify_interruption("quota_exhausted")["status"] == "wait_resume"
    assert classify_interruption("transient_connection_error")["status"] == "resumable_pending"
