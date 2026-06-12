from __future__ import annotations


INTEGRATION_LEVELS = {
    "reference_only",
    "schema_reference",
    "contract_inclusion",
    "local_adapter",
    "local_original_library",
    "limited_real_integration",
    "real_integration",
    "needs_strengthening",
    "stop_integration",
}


def evaluate_integration(data: dict) -> dict:
    claimed = data.get("claimed_level")
    actual = data.get("actual_level")
    errors = []
    if claimed not in INTEGRATION_LEVELS or actual not in INTEGRATION_LEVELS:
        errors.append("invalid integration level")
    if claimed == "real_integration" and actual != "real_integration":
        errors.append("reference or limited integration claimed as real integration")
    if data.get("missing_dependency") and data.get("status") == "passed":
        errors.append("missing dependency claimed as passed")
    if data.get("ui_executable") and not data.get("runtime_executable"):
        errors.append("UI display claimed as executable runtime")
    return {"status": "failed" if errors else "passed", "errors": errors}
