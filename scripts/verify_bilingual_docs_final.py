from __future__ import annotations

from final_gate_common import ROOT, public_doc_paths, write_report


def main() -> int:
    zh = (ROOT / "README.md").read_text(encoding="utf-8")
    en = (ROOT / "README.en.md").read_text(encoding="utf-8")
    docs = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in public_doc_paths())
    lower = docs.lower()
    checks = {
        "readme_zh_primary": "中文 | [English]" in zh and "项目级 6-Skill AI 编程治理包" in zh,
        "readme_en_mirror": "[中文](README.md) | English" in en and "project-level six-skill AI coding governance package" in en,
        "start_here_pair": (ROOT / "START_HERE.md").exists() and (ROOT / "START_HERE.en.md").exists(),
        "docs_pairs": {p.name for p in (ROOT / "docs" / "zh-CN").glob("*.md")} == {p.name for p in (ROOT / "docs" / "en").glob("*.md")},
        "no_placeholders": not any(term in docs for term in ["TODO", "coming soon", "后续补齐", "P1", "P2"]),
        "no_derogatory_terms": not any(term in docs for term in ["傻瓜式", "小白"]),
        "no_plugin_overclaim": "official codex plugin" not in lower.replace("not an official codex plugin", "").replace("不是官方 codex 插件", "") and "official claude plugin" not in lower.replace("not an official claude plugin", "").replace("不是官方 claude 插件", ""),
        "no_quota_bypass": "does not bypass quota limits" in lower and "不能绕过平台额度" in docs,
        "v1_positioning_consistent": "commercial stable release" in lower,
    }
    return write_report("bilingual_docs_final_report", checks)


if __name__ == "__main__":
    raise SystemExit(main())
