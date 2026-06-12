from pathlib import Path


def test_required_top_level_paths_exist():
    required = [
        "README.md",
        "README.zh-CN.md",
        "AGENTS.md",
        "CHANGELOG.md",
        "LICENSE",
        "docs/PROJECT_POSITIONING.md",
        "docs/SKILL_DESIGN_PRINCIPLES.md",
        "docs/AUDIT_SCHEMA.md",
        "docs/USAGE.md",
        "docs/ROADMAP.md",
        "examples",
        "tests",
    ]
    for name in required:
        assert Path(name).exists(), name


def test_skill_required_paths_exist():
    for skill in [
        "heitang-codex-completion-auditor",
        "heitang-codex-longrun-guard",
        "heitang-evidence-gate-runner",
    ]:
        root = Path("skills") / skill
        for name in ["SKILL.md", "README.md", "templates", "examples", "checklists", "schemas", "tests"]:
            assert (root / name).exists(), f"{skill}/{name}"


def test_rule_packs_exist():
    for pack in ["external_integration_judge", "stability_gate", "truth_surface_sync"]:
        assert (Path("rule_packs") / pack / "README.md").exists()
