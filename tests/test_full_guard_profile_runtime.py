import json

from heitang_governance.guards.runtime_gates import full_guard_profile


def test_full_guard_profile_aggregates_six_skills(tmp_path):
    task = tmp_path / "task.json"
    task.write_text(json.dumps({"task_id": "t", "goal": "g"}), encoding="utf-8")
    result = full_guard_profile(tmp_path, task, tmp_path / "out")
    assert result["status"] == "needs_fix"
    assert (tmp_path / "out" / "full_guard_report.json").exists()
    assert (tmp_path / "out" / "skill_results" / "longrun_guard_report.json").exists()
