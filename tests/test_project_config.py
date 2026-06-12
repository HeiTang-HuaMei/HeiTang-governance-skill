from heitang_governance.guards.guard_profile import SIX_SKILLS
from heitang_governance.project_setup.project_config import project_config


def test_project_config_defaults_are_preventive():
    config = project_config("codex")
    assert config["governance_profile.json"]["profile_id"] == "full"
    assert config["enabled_skills.json"]["enabled_skills"] == SIX_SKILLS
    approval = config["approval_policy.json"]
    assert approval["auto_approve_requests"] is False
    assert approval["allow_low_risk_auto_approval"] is False
    assert "git_push" in approval["high_risk_actions_never_auto_approve"]
