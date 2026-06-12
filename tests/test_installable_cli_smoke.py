import subprocess
import sys
from pathlib import Path
import tomllib

import importlib.metadata
import json

from heitang_governance import __version__


def run_cli(*args):
    return subprocess.run([sys.executable, "-m", "heitang_governance.cli", *args], text=True, capture_output=True)


def test_package_entry_point_exists():
    entry_points = importlib.metadata.entry_points(group="console_scripts")
    names = {entry.name for entry in entry_points}
    assert "heitang-governance" in names


def test_cli_help_exits_zero():
    result = run_cli("--help")
    assert result.returncode == 0
    assert "heitang-governance" in result.stdout


def test_major_subcommands_expose_help():
    for command in [
        "validate-report",
        "build-audit-ledger",
        "classify-env-dependency",
        "check-release-scope",
        "check-workspace-memory-lock",
        "check-core-ui-contract",
        "check-version-consistency",
        "export-skill",
    ]:
        result = run_cli(command, "--help")
        assert result.returncode == 0, command


def test_package_metadata_has_version():
    assert __version__ == "0.5.0a0"
    data = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    assert data["project"]["version"] == "0.5.0a0"


def test_examples_path_exists_in_local_bundle():
    assert Path("examples/dogfood_project_01_style_env_blocked").exists()


def test_skill_pack_metadata_exists():
    assert Path("SKILL_PACK.json").exists()
    assert Path("SKILL_PACK.md").exists()


def test_install_scripts_exist():
    for name in ["install/install_windows.ps1", "install/install_local_venv.ps1", "install/smoke_windows.ps1", "install/README.md"]:
        assert Path(name).exists()


def test_release_scripts_exist():
    assert Path("scripts/build_release_artifact.py").exists()
    assert Path("scripts/verify_release_artifact.py").exists()


def test_sanitized_example_cli_smoke():
    result = run_cli("classify-env-dependency", "--target", "examples/dogfood_project_01_style_env_blocked")
    assert result.returncode == 0
    assert "env_blocked" in result.stdout


def test_project_01_policy_declared():
    text = Path("SKILL_PACK.json").read_text(encoding="utf-8")
    assert '"project_01_touch_policy": "forbidden"' in text


def test_skill_pack_offline_flags():
    data = json.loads(Path("SKILL_PACK.json").read_text(encoding="utf-8"))
    assert data["offline_capable"] is True
    assert data["network_required"] is False
    assert data["external_api_required"] is False


def test_release_docs_warn_not_ready():
    text = Path("docs/DOWNLOADABLE_SKILL_PACK_SPEC.md").read_text(encoding="utf-8")
    assert "not stable" in text
    assert "PyPI ready" in text
