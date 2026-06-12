from pathlib import Path

from heitang_governance.core import check_workspace_memory_lock


def make_project(root: Path, readme="v0.3 auditable-loop alpha", agents="See docs/PROJECT_POSITIONING.md"):
    (root / "docs").mkdir(parents=True)
    (root / "AGENTS.md").write_text(agents, encoding="utf-8")
    (root / "README.md").write_text(readme, encoding="utf-8")
    (root / "docs" / "LEDGER.md").write_text("ledger", encoding="utf-8")
    (root / "docs" / "ROADMAP.md").write_text("roadmap", encoding="utf-8")
    (root / "docs" / "PROJECT_POSITIONING.md").write_text("positioning", encoding="utf-8")


def test_valid_project_passes(tmp_path):
    make_project(tmp_path)
    assert check_workspace_memory_lock(tmp_path)["status"] == "passed"


def test_missing_agents_fails(tmp_path):
    make_project(tmp_path)
    (tmp_path / "AGENTS.md").unlink()
    assert check_workspace_memory_lock(tmp_path)["status"] == "failed"


def test_stale_mvp_wording_needs_fix(tmp_path):
    make_project(tmp_path, readme="MVP-only")
    assert check_workspace_memory_lock(tmp_path)["status"] == "needs_fix"


def test_missing_ledger_fails(tmp_path):
    make_project(tmp_path)
    (tmp_path / "docs" / "LEDGER.md").unlink()
    assert check_workspace_memory_lock(tmp_path)["status"] == "failed"


def test_contradictory_goal_wording_needs_fix(tmp_path):
    make_project(tmp_path, readme="release ready")
    assert check_workspace_memory_lock(tmp_path)["status"] == "needs_fix"


def test_report_outputs_files(tmp_path):
    make_project(tmp_path / "project")
    out = tmp_path / "out"
    check_workspace_memory_lock(tmp_path / "project", out)
    assert (out / "workspace_memory_lock_report.json").exists()
    assert (out / "workspace_memory_lock_report.md").exists()
