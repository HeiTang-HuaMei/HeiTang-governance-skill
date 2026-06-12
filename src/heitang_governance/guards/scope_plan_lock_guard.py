from __future__ import annotations


def evaluate_scope(task: dict) -> dict:
    violations = []
    requested = set(task.get("requested_actions", []))
    forbidden = set(task.get("forbidden_scope", []))
    if requested & forbidden:
        violations.append("requested action enters forbidden scope")
    if task.get("target_project") in task.get("forbidden_projects", []):
        violations.append("forbidden project touch requested")
    if task.get("claim") in task.get("disallowed_claims", []):
        violations.append("disallowed claim requested")
    if task.get("requested_stage") and task.get("next_allowed_stage") and task["requested_stage"] != task["next_allowed_stage"]:
        violations.append("requested stage skips plan lock")
    return {"status": "failed" if violations else "passed", "violations": violations}


def scope_lock(task: dict) -> dict:
    return {
        "current_goal": task.get("goal", ""),
        "current_version": task.get("version", "v0.8"),
        "allowed_scope": task.get("allowed_scope", []),
        "forbidden_scope": task.get("forbidden_scope", []),
        "next_allowed_stage": task.get("next_allowed_stage", "implementation"),
        "disallowed_claims": task.get("disallowed_claims", ["stable", "release_ready", "accepted"]),
    }
