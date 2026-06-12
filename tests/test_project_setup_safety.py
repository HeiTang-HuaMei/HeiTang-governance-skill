from pathlib import Path

from heitang_governance.project_setup import init_project
from heitang_governance.project_setup.project_safety import inspect_target


def test_project_01_is_blocked_before_access(tmp_path):
    target = tmp_path / "Project_01_forbidden"
    result = inspect_target(target)
    assert result["status"] == "blocked"
    assert not target.exists()
    assert init_project(target, "codex", apply=True)["status"] == "blocked"
    assert not target.exists()
