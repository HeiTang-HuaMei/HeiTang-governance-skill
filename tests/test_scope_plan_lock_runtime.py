import json

from heitang_governance.guards.runtime_gates import run_skill


def test_scope_drift_blocks(tmp_path):
    state = tmp_path / "state"
    state.mkdir()
    (state / "task_state.json").write_text("{}", encoding="utf-8")
    (state / "scope_input.json").write_text(json.dumps({"requested_stage": "v1.0", "next_allowed_stage": "v0.9"}), encoding="utf-8")
    assert run_skill("scope-plan-lock", tmp_path, state, tmp_path / "out")["status"] == "scope_drift"
