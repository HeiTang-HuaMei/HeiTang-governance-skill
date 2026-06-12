from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "artifacts" / "docs" / "v0.9"


def main() -> int:
    zh = ROOT / "docs" / "zh-CN"
    en = ROOT / "docs" / "en"
    zh_files = {path.name for path in zh.glob("*.md")}
    en_files = {path.name for path in en.glob("*.md")}
    public = [ROOT / "README.md", ROOT / "README.en.md", ROOT / "START_HERE.md", ROOT / "START_HERE.en.md", *zh.glob("*.md"), *en.glob("*.md")]
    text = "\n".join(path.read_text(encoding="utf-8") for path in public)
    lowered = text.lower()
    forbidden = ["P1", "P2", "后续补齐", "以后再完善", "later polish", "coming soon", "TODO"]
    derogatory = ["傻瓜式", "小白", "不会代码的人很傻"]
    checks = {
        "readme_zh_primary": "项目定位" in (ROOT / "README.md").read_text(encoding="utf-8"),
        "readme_en_exists": (ROOT / "README.en.md").stat().st_size > 100,
        "start_here_zh_primary": "从这里开始" in (ROOT / "START_HERE.md").read_text(encoding="utf-8"),
        "start_here_en_exists": (ROOT / "START_HERE.en.md").stat().st_size > 100,
        "docs_zh_cn_exists": zh.is_dir(),
        "docs_en_exists": en.is_dir(),
        "bilingual_pairs_complete": zh_files == en_files and bool(zh_files),
        "no_backlog_tiers": not any(term in text for term in forbidden),
        "no_derogatory_terms": not any(term in text for term in derogatory),
        "no_plugin_overclaim": "official codex plugin" not in lowered and "official claude plugin" not in lowered,
        "no_quota_bypass_claim": "can bypass quota limits" not in lowered and "可以绕过额度" not in text,
        "v1_commercial_release_positioning_present": "commercial stable release" in lowered,
    }
    status = "passed" if all(checks.values()) else "needs_fix"
    report = {"status": status, **checks}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "github_docs_checklist.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = ["# GitHub Docs Checklist", "", f"Status: `{status}`", ""]
    lines.extend(f"- {name}: `{value}`" for name, value in checks.items())
    (OUTPUT / "github_docs_checklist.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if status == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
