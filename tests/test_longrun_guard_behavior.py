import json

from heitang_governance.core import append_heartbeat, init_longrun, validate_longrun


def test_init_creates_required_files(tmp_path):
    result = init_longrun(tmp_path, "task-1", "item-1")
    assert result["status"] == "passed"
    assert (tmp_path / "last_safe_commit_point.md").exists()


def test_append_heartbeat_valid_status(tmp_path):
    init_longrun(tmp_path, "task-1", "item-1")
    assert append_heartbeat(tmp_path, "resume", "recovered")["status"] == "passed"
    assert validate_longrun(tmp_path)["status"] == "passed"


def test_missing_next_action_fails(tmp_path):
    init_longrun(tmp_path, "task-1", "item-1")
    state = json.loads((tmp_path / "current_task_state.json").read_text(encoding="utf-8"))
    del state["next_action"]
    (tmp_path / "current_task_state.json").write_text(json.dumps(state), encoding="utf-8")
    assert "missing state field: next_action" in validate_longrun(tmp_path)["errors"]


def test_plan_lock_conflict_fails(tmp_path):
    init_longrun(tmp_path, "task-1", "item-1")
    lock = json.loads((tmp_path / "current_plan_lock.json").read_text(encoding="utf-8"))
    lock["current_item"] = "other"
    (tmp_path / "current_plan_lock.json").write_text(json.dumps(lock), encoding="utf-8")
    assert validate_longrun(tmp_path)["status"] == "failed"


def test_empty_heartbeat_fails(tmp_path):
    init_longrun(tmp_path, "task-1", "item-1")
    (tmp_path / "heartbeat.jsonl").write_text("", encoding="utf-8")
    assert "heartbeat is empty" in validate_longrun(tmp_path)["errors"]


def test_stale_checkpoint_fails(tmp_path):
    init_longrun(tmp_path, "task-1", "item-1")
    (tmp_path / "resume_checkpoint.md").write_text("STALE", encoding="utf-8")
    assert "checkpoint is stale" in validate_longrun(tmp_path)["errors"]


def test_invalid_longrun_status_fails(tmp_path):
    init_longrun(tmp_path, "task-1", "item-1")
    state = json.loads((tmp_path / "current_task_state.json").read_text(encoding="utf-8"))
    state["status"] = "weird"
    (tmp_path / "current_task_state.json").write_text(json.dumps(state), encoding="utf-8")
    assert "invalid longrun status" in validate_longrun(tmp_path)["errors"]


def test_invalid_heartbeat_status_is_invalid_claim(tmp_path):
    init_longrun(tmp_path, "task-1", "item-1")
    assert append_heartbeat(tmp_path, "phase", "made_up")["status"] == "invalid_claim"
