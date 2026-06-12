from heitang_governance.longrun import approve, config


def test_longrun_approval_defaults_false(tmp_path):
    policy = config(tmp_path)["approval_policy"]
    assert policy["auto_approve_requests"] is False
    assert approve(tmp_path, "git_push")["status"] == "blocked"
