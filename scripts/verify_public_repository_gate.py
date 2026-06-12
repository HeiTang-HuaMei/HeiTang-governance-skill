from __future__ import annotations

from final_gate_common import ROOT, public_doc_paths, write_report


def main() -> int:
    zh_docs = {p.name for p in (ROOT / "docs" / "zh-CN").glob("*.md")}
    en_docs = {p.name for p in (ROOT / "docs" / "en").glob("*.md")}
    public = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in public_doc_paths())
    lower = public.lower()
    checks = {
        "readme_zh_primary": "项目定位" in (ROOT / "README.md").read_text(encoding="utf-8"),
        "readme_en_complete": (ROOT / "README.en.md").stat().st_size > 500,
        "start_here_pair_complete": (ROOT / "START_HERE.md").exists() and (ROOT / "START_HERE.en.md").exists(),
        "legal_and_support_files_present": all((ROOT / p).exists() for p in ["LICENSE", "SECURITY.md", "SECURITY.en.md", "CONTRIBUTING.md", "CONTRIBUTING.en.md", "CHANGELOG.md", "CHANGELOG.en.md"]),
        "docs_pairs_complete": zh_docs == en_docs and bool(zh_docs),
        "no_todo_or_placeholder": not any(term in public for term in ["TODO", "coming soon", "后续补齐"]),
        "codex_claude_supported": "Codex" in public and "Claude Code" in public,
        "no_overclaim": "marketplace ready" not in lower and "fully automatic cloud service" not in lower and "official codex plugin" not in lower.replace("not an official codex plugin", "").replace("不是官方 codex 插件", ""),
        "longrun_quota_boundary": "不能绕过平台额度" in public and "does not bypass quota limits" in lower,
        "no_derogatory_terms": not any(term in public for term in ["傻瓜式", "小白", "包治百病"]),
        "no_generic_mainline": "Generic 主线" not in public and "Generic mainline" not in public,
        "first_screen_value": "项目级 6-Skill AI 编程治理包" in (ROOT / "README.md").read_text(encoding="utf-8"),
    }
    return write_report("public_repository_gate_report", checks)


if __name__ == "__main__":
    raise SystemExit(main())
