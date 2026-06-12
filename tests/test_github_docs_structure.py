from pathlib import Path


DOCS = [
    "PROJECT_LEVEL_GOVERNANCE.md", "CODEX_PROJECT_SETUP.md", "CLAUDE_CODE_PROJECT_SETUP.md",
    "FULL_GUARD_PROFILE.md", "SIX_SKILLS.md", "LONGRUN_GUARD.md", "QA_GRADE_TEST_GATE.md",
    "MANAGED_BLOCK_POLICY.md", "PITFALL_MEMORY_PACK.md", "COMMON_FAILURES_AND_FIXES.md",
    "NO_CODE_USER_GUIDE.md", "VERIFY_PROJECT_GOVERNANCE.md", "SECURITY.md",
    "COMMERCIAL_RELEASE.md", "FAQ.md",
]


def test_github_docs_structure_is_complete():
    for name in ["README.md", "README.en.md", "START_HERE.md", "START_HERE.en.md"]:
        assert Path(name).stat().st_size > 100
    for name in DOCS:
        assert (Path("docs/zh-CN") / name).stat().st_size > 100
        assert (Path("docs/en") / name).stat().st_size > 100
