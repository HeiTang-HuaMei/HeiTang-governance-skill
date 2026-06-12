from heitang_governance.guards.guard_profile import SIX_SKILLS, full_profile, get_profile


def test_full_profile_enables_six_skills():
    profile = full_profile()
    assert len(profile["enabled_skills"]) == 6
    assert profile["enabled_skills"] == SIX_SKILLS


def test_full_profile_is_default_preventive():
    profile = full_profile()
    assert profile["default"] is True
    assert profile["mode"] == "preventive"


def test_unknown_profile_fails():
    assert get_profile("minimal")["status"] == "failed"
