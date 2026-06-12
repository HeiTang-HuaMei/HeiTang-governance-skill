import json

from heitang_governance.guards.runtime_gates import run_skill


def test_repeated_pitfall_blocks(tmp_path):
    state = tmp_path / "state"
    state.mkdir()
    (state / "task_state.json").write_text("{}", encoding="utf-8")
    (state / "pitfall_input.json").write_text(json.dumps({"observed_pitfalls": ["fake_real_integration"]}), encoding="utf-8")
    assert run_skill("pitfall-memory", tmp_path, state, tmp_path / "out")["status"] == "blocked"
