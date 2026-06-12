from pathlib import Path


FORBIDDEN = ["P1", "P2", "后续补齐", "以后再完善", "later polish", "coming soon", "TODO", "傻瓜式", "小白"]


def test_v09_public_docs_have_no_backlog_tiers_or_derogatory_terms():
    paths = [
        Path("README.md"), Path("README.en.md"), Path("START_HERE.md"), Path("START_HERE.en.md"),
        *Path("docs/zh-CN").glob("*.md"), *Path("docs/en").glob("*.md"),
    ]
    combined = "\n".join(path.read_text(encoding="utf-8") for path in paths)
    for term in FORBIDDEN:
        assert term not in combined
