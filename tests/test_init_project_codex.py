from heitang_governance.project_setup import init_project


def test_codex_dry_run_does_not_write(tmp_path):
    target = tmp_path / "codex-project"
    result = init_project(target, "codex")
    assert result["mode"] == "dry-run"
    assert result["no_write_confirmation"] is True
    assert not target.exists()


def test_codex_apply_writes_agents_and_config(tmp_path):
    target = tmp_path / "codex-project"
    result = init_project(target, "codex", apply=True)
    assert result["final_status"] == "applied"
    assert "<!-- BEGIN HEITANG GOVERNANCE -->" in (target / "AGENTS.md").read_text(encoding="utf-8")
    assert (target / ".heitang-governance" / "governance_profile.json").exists()
