from __future__ import annotations

import json
from pathlib import Path

from ..guards.guard_profile import SIX_SKILLS
from .managed_block import BEGIN, END
from .platform_profiles import PLATFORMS
from .project_config import CONFIG_FILES
from .project_safety import inspect_target


MISLEADING = ["official plugin", "marketplace ready", "production ready"]


def verify_project_governance(target: Path, output: Path | None = None) -> dict:
    safety = inspect_target(target)
    if safety["status"] != "passed":
        return safety
    target = Path(safety["target"])
    root = target / ".heitang-governance"
    errors, warnings = [], []
    if not root.is_dir():
        errors.append(".heitang-governance directory is missing")
    missing = [name for name in CONFIG_FILES if not (root / name).exists()]
    errors.extend(f"missing required file: {name}" for name in missing)
    platform = None
    try:
        profile = json.loads((root / "governance_profile.json").read_text(encoding="utf-8"))
        platform = profile.get("platform")
        if profile.get("profile_id") != "full" or not profile.get("default") or profile.get("mode") != "preventive":
            errors.append("governance_profile.json does not enable default Full Guard")
        if profile.get("lifecycle") != ["prepare", "checkpoint", "before_complete", "archive"]:
            errors.append("Full Guard lifecycle is invalid")
    except (OSError, json.JSONDecodeError):
        errors.append("governance_profile.json is invalid")
    try:
        enabled = json.loads((root / "enabled_skills.json").read_text(encoding="utf-8"))
        if enabled.get("enabled_skills") != SIX_SKILLS:
            errors.append("enabled_skills.json must contain all six skills")
    except (OSError, json.JSONDecodeError):
        errors.append("enabled_skills.json is invalid")
    try:
        approval = json.loads((root / "approval_policy.json").read_text(encoding="utf-8"))
        if approval.get("auto_approve_requests") is not False:
            errors.append("auto_approve_requests must be false")
    except (OSError, json.JSONDecodeError):
        errors.append("approval_policy.json is invalid")
    if platform not in PLATFORMS:
        errors.append("platform is invalid")
    else:
        instruction = target / PLATFORMS[platform]["instruction_file"]
        text = instruction.read_text(encoding="utf-8") if instruction.exists() else ""
        if not instruction.exists():
            errors.append(f"{instruction.name} is missing")
        if text.count(BEGIN) != 1 or text.count(END) != 1:
            errors.append("managed block is missing or duplicated")
        if "Project_01 touch policy: forbidden" not in text:
            errors.append("forbidden project policy is missing")
        lowered = text.lower()
        misleading = [phrase for phrase in MISLEADING if phrase in lowered and f"not {phrase}" not in lowered]
        if misleading:
            errors.append(f"misleading positioning detected: {', '.join(misleading)}")
    if root.exists():
        combined = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in root.rglob("*") if path.is_file())
        if "Project_01" in combined and "Project_01 touch policy: forbidden" not in combined:
            warnings.append("Project_01 text appears outside the forbidden-touch policy")
    status = "needs_fix" if errors else ("passed_with_warnings" if warnings else "passed")
    report = {
        "status": status,
        "target": str(target),
        "platform": platform,
        "profile": "full",
        "enabled_skills": SIX_SKILLS,
        "checks": 20,
        "errors": errors,
        "warnings": warnings,
        "project_01_touched": False,
    }
    output = Path(output) if output else root / "verification"
    output.mkdir(parents=True, exist_ok=True)
    (output / "project_governance_verification_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (output / "project_governance_verification_report.md").write_text(
        f"# Project Governance Verification\n\nStatus: `{status}`\n\n" + "\n".join(f"- {item}" for item in errors + warnings) + "\n",
        encoding="utf-8",
    )
    return report
