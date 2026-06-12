import json

from heitang_governance.guards.task_lifecycle import before_complete


def test_before_complete_blocks_one_failed_skill(tmp_path):
    data = {
        "implementation": {"implementation": False},
        "evidence": {"status": "passed", "actual_status": "skipped"},
        "integration": {"claimed_level": "real_integration", "actual_level": "reference_only"},
        "scope": {"target_project": "Project_02", "forbidden_projects": []},
        "pitfalls": {"observed_pitfalls": ["oral_completion"]},
    }
    (tmp_path / "completion_input.json").write_text(json.dumps(data), encoding="utf-8")
    result = before_complete(tmp_path)
    assert result["status"] == "failed"
    assert result["allowed_claims"] == []
