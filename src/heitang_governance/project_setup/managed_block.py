from __future__ import annotations

import difflib
from pathlib import Path


BEGIN = "<!-- BEGIN HEITANG GOVERNANCE -->"
END = "<!-- END HEITANG GOVERNANCE -->"


def governance_block() -> str:
    rules = [
        "Default to the Full Guard Profile for implementation tasks.",
        "Run prepare-task logic before implementation.",
        "Checkpoint long-running tasks.",
        "Run before-complete before any completion claim.",
        "Do not claim oral completion.",
        "Do not claim completion without evidence.",
        "Do not claim passed when testing is insufficient.",
        "Do not claim reference_only work as real_integration.",
        "Use invalid_claim when the claim contradicts evidence.",
        "Do not report env_blocked, skipped, or deferred as passed.",
        "Never touch a forbidden project. Project_01 touch policy: forbidden.",
        "Do not describe this toolkit as a plugin or official integration.",
    ]
    body = "\n".join(f"- {rule}" for rule in rules)
    return f"{BEGIN}\n\n# HeiTang Governance\n\n{body}\n\n{END}"


def count_blocks(text: str) -> int:
    return min(text.count(BEGIN), text.count(END))


def render_managed_block(original: str, block: str | None = None) -> dict:
    block = block or governance_block()
    begin_count = original.count(BEGIN)
    end_count = original.count(END)
    warnings = []
    if begin_count > 1 or end_count > 1:
        warnings.append("multiple managed block markers detected")
    if begin_count != end_count:
        return {"status": "invalid", "content": original, "warnings": warnings, "errors": ["unbalanced managed block markers"]}
    if begin_count == 0:
        separator = "\n\n" if original and not original.endswith("\n\n") else ""
        content = f"{original}{separator}{block}\n"
        action = "create_block"
    elif begin_count == 1:
        start = original.index(BEGIN)
        finish = original.index(END, start) + len(END)
        content = original[:start] + block + original[finish:]
        action = "update_block"
    else:
        return {"status": "needs_fix", "content": original, "warnings": warnings, "errors": ["multiple managed blocks require manual repair"]}
    return {"status": "passed", "content": content, "action": action, "warnings": warnings}


def plan_managed_block(path: Path) -> dict:
    original = path.read_text(encoding="utf-8") if path.exists() else ""
    rendered = render_managed_block(original)
    diff = "".join(
        difflib.unified_diff(
            original.splitlines(keepends=True),
            rendered["content"].splitlines(keepends=True),
            fromfile=str(path),
            tofile=str(path),
        )
    )
    return {**rendered, "path": str(path), "diff": diff, "would_write": rendered["content"] != original}


def apply_managed_block(path: Path) -> dict:
    plan = plan_managed_block(path)
    if plan["status"] != "passed":
        return plan
    existed = path.exists()
    if plan["would_write"]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(plan["content"], encoding="utf-8")
    return {
        "status": "passed",
        "path": str(path),
        "action": "updated" if existed else "created",
        "changed": plan["would_write"],
        "warnings": plan["warnings"],
    }
