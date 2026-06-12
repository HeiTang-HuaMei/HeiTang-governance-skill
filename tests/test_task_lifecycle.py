import json

from heitang_governance.guards.task_lifecycle import prepare_task


def task_file(tmp_path):
    path = tmp_path / "task.json"
    path.write_text(json.dumps({"task_id": "t", "goal": "g"}), encoding="utf-8")
    return path


def test_prepare_generates_lifecycle_assets(tmp_path):
    out = tmp_path / "state"
    assert prepare_task("full", task_file(tmp_path), out)["status"] == "passed"
    for name in ["task_guard.json", "test_plan.json", "pitfall_rules.md", "resume_protocol.md", "task_state.json"]:
        assert (out / name).exists()


def test_prepare_uses_full_profile(tmp_path):
    out = tmp_path / "state"
    prepare_task("full", task_file(tmp_path), out)
    guard = json.loads((out / "task_guard.json").read_text(encoding="utf-8"))
    assert len(guard["enabled_skills"]) == 6
