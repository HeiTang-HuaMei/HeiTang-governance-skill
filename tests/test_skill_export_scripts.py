from pathlib import Path


def test_build_skill_exports_script_exists():
    assert Path("scripts/build_skill_exports.py").exists()


def test_verify_skill_exports_script_exists():
    assert Path("scripts/verify_skill_exports.py").exists()


def test_import_docs_exist():
    for name in ["docs/CODEX_IMPORT.md", "docs/CLAUDE_IMPORT.md", "docs/GENERIC_VIBE_CODING_IMPORT.md", "docs/SKILL_EXPORT_SPEC.md"]:
        assert Path(name).exists()


def test_root_export_manifest_exists():
    assert Path("SKILL_EXPORT_MANIFEST.json").exists()
    assert Path("SKILL_EXPORT_MANIFEST.md").exists()
