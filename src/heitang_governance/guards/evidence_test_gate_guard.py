from __future__ import annotations


TEST_LEVELS = [
    "unit",
    "integration",
    "cli_smoke",
    "negative",
    "boundary",
    "regression",
    "contract_schema",
    "artifact_manifest_checksum",
    "docs_truth_surface",
]


def generate_test_plan(task: dict) -> dict:
    return {
        "task_id": task.get("task_id", "task"),
        "levels": [{"level": level, "required": True, "status": "pending"} for level in TEST_LEVELS],
        "qa_grade": True,
    }


def evaluate_evidence(data: dict) -> dict:
    errors = []
    status = data.get("status")
    if status == "passed" and data.get("actual_status") in {"skipped", "deferred", "env_blocked", "quota_blocked"}:
        errors.append("non-passed result represented as passed")
    if status == "passed" and data.get("exitcode") is None:
        errors.append("passed result missing exit code")
    if status == "passed" and not data.get("log_or_report"):
        errors.append("passed result missing log or report")
    if data.get("major_feature") and data.get("test_levels") == ["cli_smoke"]:
        errors.append("major feature cannot be validated by smoke only")
    return {"status": "failed" if errors else "passed", "errors": errors}
