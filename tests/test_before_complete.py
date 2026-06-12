import json

from heitang_governance.guards.task_lifecycle import before_complete


def write_input(root, data):
    root.mkdir()
    (root / "completion_input.json").write_text(json.dumps(data), encoding="utf-8")


def valid_input():
    return {
        "implementation": {key: True for key in ["implementation", "entrypoint", "schema_contract", "tests", "runtime_evidence", "status_sync", "boundary"]},
        "evidence": {"status": "passed", "actual_status": "passed", "exitcode": 0, "log_or_report": True, "test_levels": ["unit", "negative"]},
        "integration": {"claimed_level": "real_integration", "actual_level": "real_integration"},
        "scope": {},
        "pitfalls": {},
    }


def test_before_complete_passes_valid_input(tmp_path):
    write_input(tmp_path / "state", valid_input())
    assert before_complete(tmp_path / "state")["status"] == "passed"


def test_before_complete_missing_evidence_fails(tmp_path):
    data = valid_input()
    data["implementation"]["runtime_evidence"] = False
    write_input(tmp_path / "state", data)
    assert before_complete(tmp_path / "state")["status"] == "failed"


def test_before_complete_missing_exitcode_fails(tmp_path):
    data = valid_input()
    data["evidence"]["exitcode"] = None
    write_input(tmp_path / "state", data)
    assert before_complete(tmp_path / "state")["status"] == "failed"
