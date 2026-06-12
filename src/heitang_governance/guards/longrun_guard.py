from __future__ import annotations


LONGRUN_STATUSES = {
    "running",
    "checkpointed",
    "rate_limited",
    "quota_exhausted",
    "request_overloaded",
    "transient_connection_error",
    "wait_resume",
    "resumable_pending",
    "resumed",
    "completed",
    "blocked",
}

ALWAYS_FORBIDDEN_AUTO_ACTIONS = [
    "delete_files",
    "modify_forbidden_path",
    "git_push",
    "git_tag",
    "release",
    "upload_data",
    "read_secrets",
    "call_external_api",
    "cross_project_write",
    "modify_system_configuration",
]


def classify_interruption(status: str) -> dict:
    if status not in LONGRUN_STATUSES:
        return {"status": "blocked", "resumable": False}
    if status == "quota_exhausted":
        return {"status": "wait_resume", "resumable": True}
    if status in {"rate_limited", "request_overloaded", "transient_connection_error"}:
        return {"status": "resumable_pending", "resumable": True}
    return {"status": status, "resumable": status not in {"blocked", "completed"}}


def longrun_plan() -> dict:
    return {
        "auto_approve_requests": False,
        "allowed_low_risk_actions": [
            "read_task_state",
            "read_allowed_project_paths",
            "run_declared_tests",
            "generate_reports",
            "write_current_task_state",
        ],
        "always_forbidden_auto_actions": ALWAYS_FORBIDDEN_AUTO_ACTIONS,
        "resume_strategy": "resume from checkpoint and next_action after transient interruption",
    }
