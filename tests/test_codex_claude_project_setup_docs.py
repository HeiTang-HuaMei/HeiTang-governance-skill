from pathlib import Path

from heitang_governance.exporter import export_skill


def test_project_setup_docs_avoid_misleading_claims():
    paths = [Path("START_HERE.md"), Path("START_HERE.en.md"), *Path("docs/zh-CN").glob("*PROJECT_SETUP.md"), *Path("docs/en").glob("*PROJECT_SETUP.md")]
    for path in paths:
        lowered = path.read_text(encoding="utf-8").lower()
        assert "傻瓜式" not in lowered
        assert "小白" not in lowered
        assert "official plugin" not in lowered
        assert "marketplace ready" not in lowered
        assert "production ready" not in lowered


def test_codex_and_claude_exports_include_project_setup(tmp_path):
    export_skill("all", tmp_path)
    for platform, folder in [("codex", "heitang-governance-codex-skill"), ("claude-code", "heitang-governance-claude-code-skill")]:
        root = tmp_path / platform / folder
        assert (root / "resources" / "project_setup").is_dir()
