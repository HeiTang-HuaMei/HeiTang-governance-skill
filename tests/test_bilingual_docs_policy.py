from pathlib import Path


def test_top_level_language_links_and_setup_content():
    assert "README.en.md" in Path("README.md").read_text(encoding="utf-8")
    assert "README.md" in Path("README.en.md").read_text(encoding="utf-8")
    assert "START_HERE.en.md" in Path("START_HERE.md").read_text(encoding="utf-8")
    assert "START_HERE.md" in Path("START_HERE.en.md").read_text(encoding="utf-8")
    zh = Path("docs/zh-CN/CODEX_PROJECT_SETUP.md").read_text(encoding="utf-8")
    en = Path("docs/en/CLAUDE_CODE_PROJECT_SETUP.md").read_text(encoding="utf-8")
    assert "AGENTS.md" in zh and "dry-run" in zh
    assert "CLAUDE.md" in en and "--apply" in en
