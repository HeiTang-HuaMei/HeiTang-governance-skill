import json

from heitang_governance.core import classify_env_dependency


def write_fixture(root, command=None, environment=None, dependencies=None, tooling=None):
    root.mkdir(parents=True, exist_ok=True)
    (root / "command_result.json").write_text(json.dumps(command or {"exitcode": 0}), encoding="utf-8")
    (root / "environment_manifest.json").write_text(json.dumps(environment or {}), encoding="utf-8")
    (root / "dependency_manifest.json").write_text(json.dumps(dependencies or {}), encoding="utf-8")
    (root / "tooling_report.json").write_text(json.dumps(tooling or {"tool_exists": True}), encoding="utf-8")


def test_tool_unavailable(tmp_path):
    write_fixture(tmp_path, tooling={"tool_exists": False})
    assert classify_env_dependency(tmp_path)["status"] == "tool_unavailable"


def test_env_blocked(tmp_path):
    write_fixture(tmp_path, environment={"network_blocked": True})
    assert classify_env_dependency(tmp_path)["status"] == "env_blocked"


def test_dependency_missing(tmp_path):
    write_fixture(tmp_path, dependencies={"required_missing": True})
    assert classify_env_dependency(tmp_path)["status"] == "dependency_missing"


def test_optional_backend_blocked(tmp_path):
    write_fixture(tmp_path, dependencies={"optional_missing": True})
    assert classify_env_dependency(tmp_path)["status"] == "optional_backend_blocked"


def test_code_failed(tmp_path):
    write_fixture(tmp_path, command={"exitcode": 2})
    assert classify_env_dependency(tmp_path)["status"] == "code_failed"


def test_deferred(tmp_path):
    write_fixture(tmp_path, command={"exitcode": 0, "deferred": True})
    assert classify_env_dependency(tmp_path)["status"] == "deferred"


def test_passed(tmp_path):
    write_fixture(tmp_path)
    assert classify_env_dependency(tmp_path)["status"] == "passed"


def test_deferred_not_passed(tmp_path):
    write_fixture(tmp_path, command={"exitcode": 0, "deferred": True, "claimed_status": "passed"})
    assert classify_env_dependency(tmp_path)["status"] == "deferred"


def test_env_blocked_not_failed(tmp_path):
    write_fixture(tmp_path, command={"exitcode": 1, "claimed_status": "failed"}, environment={"permission_blocked": True})
    assert classify_env_dependency(tmp_path)["status"] == "env_blocked"


def test_outputs_files(tmp_path):
    write_fixture(tmp_path / "target")
    result = classify_env_dependency(tmp_path / "target", tmp_path / "out")
    assert result["status"] == "passed"
    assert (tmp_path / "out" / "env_dependency_report.json").exists()
    assert (tmp_path / "out" / "env_dependency_report.md").exists()


def test_sanitized_env_blocked_fixture():
    assert classify_env_dependency("examples/dogfood_project_01_style_env_blocked")["status"] == "env_blocked"
