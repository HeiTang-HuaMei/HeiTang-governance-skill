import json

from heitang_governance.longrun import resume, start, status


def test_start_longrun_writes_session(tmp_path):
    task = tmp_path / "task.json"
    task.write_text(json.dumps({"task_id": "lr", "goal": "continue safely"}), encoding="utf-8")
    result = start(tmp_path, "codex", task, "full")
    assert result["status"] == "passed"
    session = tmp_path / ".heitang-governance" / "longrun" / "sessions" / result["session_id"]
    assert (session / "session.json").exists()
    assert status(session)["runtime_status"]["status"] == "running"
    assert "Codex continuation" in resume(session)["continuation_context"]
