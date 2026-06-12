from heitang_governance.exporter import export_skill


def test_codex_export_contains_six_skill_lifecycle(tmp_path):
    export_skill("codex", tmp_path)
    root = tmp_path / "codex" / "heitang-governance-codex-skill"
    text = (root / "SKILL.md").read_text(encoding="utf-8")
    assert "Full Guard Profile" in text
    assert "before-complete" in text
    assert (root / "resources" / "six_skills" / "README.md").exists()


def test_claude_code_export_contains_lifecycle(tmp_path):
    export_skill("claude-code", tmp_path)
    root = tmp_path / "claude-code" / "heitang-governance-claude-code-skill"
    text = (root / "SKILL.md").read_text(encoding="utf-8")
    assert "prepare-task" in text
    assert "checkpoint-task" in text
    assert (root / "CLAUDE.snippet.md").exists()


def test_generic_marked_legacy(tmp_path):
    export_skill("generic", tmp_path)
    text = (tmp_path / "generic" / "heitang-governance-agent-skill" / "README.md").read_text(encoding="utf-8")
    assert "Legacy/Experimental" in text
