import json

from heitang_governance.guards.runtime_gates import run_skill


def test_missing_exit_code_blocks_passed_claim(tmp_path):
    state = tmp_path / "state"
    state.mkdir()
    (state / "task_state.json").write_text("{}", encoding="utf-8")
    (state / "evidence_input.json").write_text(json.dumps({"status": "passed", "actual_status": "passed", "log_or_report": True}), encoding="utf-8")
    assert run_skill("evidence-test-gate", tmp_path, state, tmp_path / "out")["status"] == "invalid_claim"
