import json

from heitang_governance.core import validate_report


def write_json(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def test_valid_completion_report_passes(tmp_path):
    report = tmp_path / "report.json"
    write_json(report, {"status": "real_integration", "layers": {}, "reasons": [], "target": "x"})
    result = validate_report(report, "skills/heitang-codex-completion-auditor/schemas/completion_audit.schema.json")
    assert result["status"] == "passed"


def test_missing_required_field_fails(tmp_path):
    report = tmp_path / "report.json"
    write_json(report, {"status": "real_integration", "layers": {}, "reasons": []})
    result = validate_report(report, "skills/heitang-codex-completion-auditor/schemas/completion_audit.schema.json")
    assert result["status"] == "failed"


def test_invalid_status_enum_fails(tmp_path):
    report = tmp_path / "report.json"
    write_json(report, {"status": "maybe", "layers": {}, "reasons": [], "target": "x"})
    result = validate_report(report, "skills/heitang-codex-completion-auditor/schemas/completion_audit.schema.json")
    assert result["status"] == "failed"


def test_invalid_decision_enum_fails(tmp_path):
    schema = tmp_path / "schema.json"
    report = tmp_path / "report.json"
    write_json(schema, {"type": "object", "required": ["decision"], "properties": {"decision": {"enum": ["accept", "reject"]}}})
    write_json(report, {"decision": "maybe"})
    assert validate_report(report, schema)["status"] == "failed"


def test_deferred_written_as_passed_fails(tmp_path):
    report = tmp_path / "report.json"
    write_json(report, {"name": "gate", "status": "passed", "exitcode": 0, "baseline_id": None, "log_head": ["deferred"], "log_tail": []})
    result = validate_report(report, "skills/heitang-evidence-gate-runner/schemas/evidence_gate_result.schema.json")
    assert result["status"] == "failed"


def test_env_blocked_written_as_passed_fails(tmp_path):
    report = tmp_path / "report.json"
    write_json(report, {"name": "gate", "status": "passed", "exitcode": 0, "baseline_id": None, "log_head": ["env_blocked"], "log_tail": []})
    result = validate_report(report, "skills/heitang-evidence-gate-runner/schemas/evidence_gate_result.schema.json")
    assert result["status"] == "failed"


def test_valid_longrun_state_passes():
    result = validate_report(
        "examples/dogfood_project_01_readonly_audit/longrun/current_task_state.json",
        "skills/heitang-codex-longrun-guard/schemas/current_task_state.schema.json",
    )
    assert result["status"] == "passed"


def test_valid_external_report_passes():
    result = validate_report(
        "examples/dogfood_project_01_readonly_audit/expected/external_integration_report.json",
        "rule_packs/external_integration_judge/schema.json",
    )
    assert result["status"] == "passed"


def test_valid_truth_report_passes():
    result = validate_report(
        "examples/dogfood_project_01_readonly_audit/expected/truth_surface_report.json",
        "rule_packs/truth_surface_sync/schema.json",
    )
    assert result["status"] == "passed"
