import json

from heitang_governance.guards.task_lifecycle import checkpoint_task


def make_state(root, interruption="running"):
    root.mkdir()
    (root / "task_state.json").write_text(json.dumps({"completed": ["a"], "pending": ["b"], "evidence_paths": ["e.json"], "next_action": "b", "interruption_status": interruption}), encoding="utf-8")


def test_checkpoint_writes_files(tmp_path):
    make_state(tmp_path / "state")
    result = checkpoint_task(tmp_path / "state", "implementation")
    assert result["status"] == "passed"
    assert (tmp_path / "state" / "checkpoint.json").exists()
    assert (tmp_path / "state" / "next_action.md").exists()


def test_checkpoint_records_rate_limit(tmp_path):
    make_state(tmp_path / "state", "rate_limited")
    result = checkpoint_task(tmp_path / "state", "tests")
    assert result["checkpoint"]["resume_status"]["status"] == "resumable_pending"
