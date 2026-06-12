import json

from heitang_governance.cli import main


def test_cli_classify_env_dependency(tmp_path, capsys):
    code = main(["classify-env-dependency", "--target", "examples/dogfood_project_01_style_env_blocked", "--output", str(tmp_path)])
    data = json.loads(capsys.readouterr().out)
    assert code == 0
    assert data["status"] == "env_blocked"


def test_cli_check_release_scope(tmp_path, capsys):
    code = main(["check-release-scope", "--target", "examples/dogfood_project_01_style_release_scope", "--output", str(tmp_path)])
    data = json.loads(capsys.readouterr().out)
    assert code == 0
    assert data["status"] == "passed"
