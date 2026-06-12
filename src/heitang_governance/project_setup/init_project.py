from __future__ import annotations

import json
from pathlib import Path

from .managed_block import apply_managed_block, plan_managed_block
from .platform_profiles import get_platform
from .project_config import CONFIG_FILES, write_project_config
from .project_safety import FORBIDDEN_ACTIONS, inspect_target


def _write_report(root: Path, report: dict) -> None:
    (root / "init_project_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = ["# Init Project Report", "", f"Status: `{report['final_status']}`", "", f"Platform: `{report['platform']}`", f"Profile: `{report['profile']}`"]
    (root / "init_project_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def init_project(target: Path, platform: str, profile: str = "full", apply: bool = False) -> dict:
    safety = inspect_target(target)
    if safety["status"] != "passed":
        return safety
    if profile != "full":
        return {"status": "invalid", "errors": ["only the full profile is supported"]}
    try:
        platform_data = get_platform(platform)
    except ValueError as exc:
        return {"status": "invalid", "errors": [str(exc)]}
    target = Path(safety["target"])
    instruction = target / platform_data["instruction_file"]
    config_root = target / ".heitang-governance"
    block_plan = plan_managed_block(instruction)
    planned = [str(instruction), *(str(config_root / name) for name in CONFIG_FILES)]
    plan = {
        "status": "passed",
        "mode": "apply" if apply else "dry-run",
        "target": str(target),
        "platform": platform,
        "profile": profile,
        "planned_files": planned,
        "files_to_create": [path for path in planned if not Path(path).exists()],
        "files_to_update": [path for path in planned if Path(path).exists()],
        "managed_block_target": str(instruction),
        "managed_block_diff": block_plan.get("diff", ""),
        "policies_to_generate": CONFIG_FILES,
        "risks": block_plan.get("warnings", []),
        "no_write_confirmation": not apply,
        "project_01_touched": False,
    }
    if not apply:
        return plan
    if block_plan["status"] != "passed":
        return {"status": "needs_fix", **plan, "errors": block_plan.get("errors", [])}
    target.mkdir(parents=True, exist_ok=True)
    block_report = apply_managed_block(instruction)
    config_report = write_project_config(config_root, platform, profile)
    warnings = block_report.get("warnings", [])
    report = {
        "status": "passed" if not warnings else "passed_with_warnings",
        "files_created": config_report["files_created"],
        "files_updated": config_report["files_updated"],
        "managed_blocks_written": [str(instruction)] if block_report["changed"] else [],
        "policies_written": config_report["policies_written"],
        "warnings": warnings,
        "forbidden_actions_confirmed": FORBIDDEN_ACTIONS,
        "project_01_touched": False,
        "platform": platform,
        "profile": profile,
        "final_status": "applied" if not warnings else "needs_attention",
    }
    if block_report["action"] == "created":
        report["files_created"].append(str(instruction))
    elif block_report["changed"]:
        report["files_updated"].append(str(instruction))
    _write_report(config_root, report)
    return report
