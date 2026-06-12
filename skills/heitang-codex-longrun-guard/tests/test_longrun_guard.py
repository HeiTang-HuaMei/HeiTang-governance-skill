from heitang_governance.core import init_longrun, validate_longrun


def test_init_and_validate_longrun(tmp_path):
    assert init_longrun(tmp_path)["status"] == "passed"
    assert validate_longrun(tmp_path)["missing"] == []
