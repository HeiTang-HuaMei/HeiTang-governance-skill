from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "artifacts" / "final" / "v1.0"


def write_report(name: str, checks: dict, extra: dict | None = None) -> int:
    status = "passed" if all(checks.values()) else "needs_fix"
    report = {"status": status, **checks}
    if extra:
        report.update(extra)
    FINAL.mkdir(parents=True, exist_ok=True)
    (FINAL / f"{name}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [f"# {name.replace('_', ' ').title()}", "", f"Status: `{status}`", ""]
    lines.extend(f"- {key}: `{value}`" for key, value in checks.items())
    (FINAL / f"{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if status == "passed" else 1


def read(path: str | Path) -> str:
    return (ROOT / path).read_text(encoding="utf-8", errors="replace")


def public_doc_paths() -> list[Path]:
    return [
        ROOT / "README.md",
        ROOT / "README.en.md",
        ROOT / "START_HERE.md",
        ROOT / "START_HERE.en.md",
        *sorted((ROOT / "docs" / "zh-CN").glob("*.md")),
        *sorted((ROOT / "docs" / "en").glob("*.md")),
    ]
