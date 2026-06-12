from __future__ import annotations

import json
from pathlib import Path

from ..guards.guard_profile import SIX_SKILLS
from ..guards.longrun_guard import ALWAYS_FORBIDDEN_AUTO_ACTIONS


CONFIG_FILES = [
    "governance_profile.json",
    "enabled_skills.json",
    "platform.json",
    "task_lifecycle_policy.md",
    "longrun_policy.json",
    "approval_policy.json",
    "runtime_policy.json",
    "scope_plan_lock_policy.md",
    "implementation_reality_policy.md",
    "evidence_test_policy.md",
    "integration_boundary_policy.md",
    "pitfall_memory_index.md",
    "before_complete_policy.md",
]


def project_config(platform: str, profile: str = "full") -> dict[str, object]:
    return {
        "governance_profile.json": {
            "profile_id": profile,
            "mode": "preventive",
            "platform": platform,
            "default": True,
            "lifecycle": ["prepare", "checkpoint", "before_complete", "archive"],
        },
        "enabled_skills.json": {"enabled_skills": SIX_SKILLS},
        "platform.json": {"platform": platform, "instruction_mode": "project-level managed block"},
        "longrun_policy.json": {
            "checkpoint_required": True,
            "resume_from_checkpoint": True,
            "interruption_states": ["rate_limited", "quota_exhausted", "request_overloaded", "transient_connection_error"],
        },
        "approval_policy.json": {
            "auto_approve_requests": False,
            "allow_low_risk_auto_approval": False,
            "high_risk_actions_never_auto_approve": [
                action.replace("call_external_api", "external_api_call").replace("modify_system_configuration", "system_config_change")
                for action in ALWAYS_FORBIDDEN_AUTO_ACTIONS
            ],
        },
        "runtime_policy.json": {
            "run_skill_enabled": True,
            "full_guard_aggregates_six_skills": True,
            "before_complete_requires_all_runtime_gates": True,
        },
        "task_lifecycle_policy.md": "# Task Lifecycle Policy\n\nPrepare before implementation, checkpoint long tasks, and run before-complete before claims.\n",
        "scope_plan_lock_policy.md": "# Scope and Plan Lock Policy\n\nLock the requested scope and block forbidden-project access.\n",
        "implementation_reality_policy.md": "# Implementation Reality Policy\n\nRequire implementation, entrypoint, schema contract, tests, runtime evidence, status sync, and boundary evidence.\n",
        "evidence_test_policy.md": "# Evidence and Test Policy\n\nPreserve commands, exit codes, logs, results, and truthful statuses. Insufficient testing is not passed.\n",
        "integration_boundary_policy.md": "# Integration Boundary Policy\n\nReference-only work is not real integration. Runtime evidence is required for runtime claims.\n",
        "pitfall_memory_index.md": pitfall_index(),
        "before_complete_policy.md": "# Before Complete Policy\n\nBlock completion when required implementation, evidence, scope, integration, or pitfall checks fail.\n",
    }


def pitfall_index() -> str:
    rows = [
        ("oral_completion", "all", "completion claim lacks evidence", "implementation_reality_guard", "evidence present"),
        ("fake_real_integration", "integration", "reference called integrated", "integration_boundary_guard", "runtime integration evidence"),
        ("env_blocked_as_failed", "testing", "environment blocker confused with code failure", "evidence_test_gate_guard", "truthful status"),
        ("skipped_as_passed", "testing", "skipped gate called passed", "evidence_test_gate_guard", "exit code and status"),
        ("ui_static_as_runtime", "UI", "static asset called runtime", "integration_boundary_guard", "runtime proof"),
        ("release_scope_drift", "release", "new scope during hardening", "scope_plan_lock_guard", "scope lock"),
        ("longrun_context_loss", "long-running", "missing checkpoint", "longrun_guard", "resume evidence"),
        ("truth_surface_drift", "documentation", "status surfaces disagree", "pitfall_memory_guard", "truth sync"),
        ("full_gate_exit_code_loss", "testing", "gate exit code missing", "evidence_test_gate_guard", "exit code preserved"),
        ("forbidden_project_touch", "all", "forbidden path accessed", "scope_plan_lock_guard", "zero forbidden touch"),
        ("external_runtime_overclaim", "integration", "external runtime overstated", "integration_boundary_guard", "runtime boundary proof"),
        ("docs_truth_surface_conflict", "documentation", "README and release state conflict", "pitfall_memory_guard", "truth surfaces agree"),
    ]
    lines = ["# Pitfall Memory Index", "", "| Pitfall ID | Task Type | Trigger | Skill | Before-Complete Check |", "|---|---|---|---|---|"]
    lines.extend(f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in rows)
    return "\n".join(lines) + "\n"


def write_project_config(root: Path, platform: str, profile: str = "full") -> dict:
    root.mkdir(parents=True, exist_ok=True)
    created, updated = [], []
    for name, value in project_config(platform, profile).items():
        path = root / name
        existed = path.exists()
        text = json.dumps(value, indent=2) + "\n" if isinstance(value, dict) else value
        if not existed or path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8")
            (updated if existed else created).append(str(path))
    return {"files_created": created, "files_updated": updated, "policies_written": CONFIG_FILES}
