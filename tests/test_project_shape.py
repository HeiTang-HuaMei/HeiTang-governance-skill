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
        "docs/VERSION_PLAN.md",
        "docs/STATUS_TAXONOMY.md",
        "docs/COMPLETION_AUDITOR_SPEC.md",
        "docs/LONGRUN_GUARD_SPEC.md",
        "docs/EVIDENCE_GATE_RUNNER_SPEC.md",
        "docs/EXTERNAL_INTEGRATION_JUDGE_SPEC.md",
        "docs/STABILITY_GATE_SPEC.md",
        "docs/TRUTH_SURFACE_SYNC_SPEC.md",
        "docs/DOGFOOD_REPORT.md",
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
    packs = [
        "external_integration_judge",
        "stability_gate",
        "truth_surface_sync",
        "core_ui_contract_sync",
        "env_dependency_classifier",
        "test_suite_slimmer",
        "release_scope_guard",
        "workspace_memory_lock",
        "workspace_migration_guard",
    ]
    for pack in packs:
        root = Path("rule_packs") / pack
        for name in ["README.md", "SKILL_RULE.md", "schema.json", "tests"]:
            assert (root / name).exists(), f"{pack}/{name}"
