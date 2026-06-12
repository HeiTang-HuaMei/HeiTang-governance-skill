import json

from heitang_governance.guards.runtime_gates import run_skill


def test_reference_only_as_real_integration_blocks(tmp_path):
    state = tmp_path / "state"
    state.mkdir()
    (state / "task_state.json").write_text("{}", encoding="utf-8")
    (state / "integration_input.json").write_text(json.dumps({"claimed_level": "real_integration", "actual_level": "reference_only"}), encoding="utf-8")
    assert run_skill("integration-boundary", tmp_path, state, tmp_path / "out")["status"] == "invalid_claim"
