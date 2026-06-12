from __future__ import annotations


REQUIRED_REALITY = ["implementation", "entrypoint", "schema_contract", "tests", "runtime_evidence", "status_sync", "boundary"]


def evaluate_implementation(data: dict) -> dict:
    missing = [name for name in REQUIRED_REALITY if not data.get(name)]
    return {"status": "failed" if missing else "passed", "missing": missing}
