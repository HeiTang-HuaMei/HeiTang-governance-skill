from heitang_governance.project_setup import init_project


def test_claude_code_dry_run_does_not_write(tmp_path):
    target = tmp_path / "claude-project"
    result = init_project(target, "claude-code")
    assert result["mode"] == "dry-run"
    assert not target.exists()


def test_claude_code_apply_writes_claude_md(tmp_path):
    target = tmp_path / "claude-project"
    init_project(target, "claude-code", apply=True)
    assert "<!-- BEGIN HEITANG GOVERNANCE -->" in (target / "CLAUDE.md").read_text(encoding="utf-8")
