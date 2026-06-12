from heitang_governance.project_setup import init_project, verify_project_governance


def test_verify_applied_project_passes(tmp_path):
    target = tmp_path / "project"
    init_project(target, "codex", apply=True)
    result = verify_project_governance(target)
    assert result["status"] == "passed"


def test_verify_missing_instruction_needs_fix(tmp_path):
    target = tmp_path / "project"
    init_project(target, "codex", apply=True)
    (target / "AGENTS.md").unlink()
    assert verify_project_governance(target)["status"] == "needs_fix"


def test_verify_duplicate_block_needs_fix(tmp_path):
    target = tmp_path / "project"
    init_project(target, "codex", apply=True)
    agents = target / "AGENTS.md"
    agents.write_text(agents.read_text(encoding="utf-8") * 2, encoding="utf-8")
    assert verify_project_governance(target)["status"] == "needs_fix"
