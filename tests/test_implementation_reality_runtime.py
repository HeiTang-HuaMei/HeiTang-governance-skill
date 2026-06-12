import json

from heitang_governance.guards.runtime_gates import run_skill


def test_docs_only_blocks_implementation_claim(tmp_path):
    state = tmp_path / "state"
    state.mkdir()
    (state / "task_state.json").write_text("{}", encoding="utf-8")
    (state / "implementation_input.json").write_text(json.dumps({"docs": True, "implementation": False}), encoding="utf-8")
    assert run_skill("implementation-reality", tmp_path, state, tmp_path / "out")["status"] == "docs_only"
