import json

from heitang_governance.core import build_audit_ledger


def write_report(root, name, status):
    path = root / name
    path.write_text(json.dumps({"status": status}), encoding="utf-8")


def test_all_reports_passed_accepted(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "truth_surface_report.json", "passed")
    result = build_audit_ledger(reports, tmp_path / "out")
    assert result["final_verdict"] == "accepted"


def test_any_invalid_claim_wins(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "completion_truth_report.json", "invalid_claim")
    write_report(reports, "truth_surface_report.json", "passed")
    assert build_audit_ledger(reports, tmp_path / "out")["final_verdict"] == "invalid_claim"


def test_env_blocked_only_blocks_by_environment(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "gate.result.json", "env_blocked")
    assert build_audit_ledger(reports, tmp_path / "out")["final_verdict"] == "blocked_by_environment"


def test_failed_evidence_gate_needs_fix(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "gate.result.json", "failed")
    assert build_audit_ledger(reports, tmp_path / "out")["final_verdict"] == "needs_fix"


def test_warnings_only_accepted_with_warnings(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "external_integration_report.json", "reference_only")
    assert build_audit_ledger(reports, tmp_path / "out")["final_verdict"] == "accepted_with_warnings"


def test_ledger_outputs_files(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "truth_surface_report.json", "passed")
    build_audit_ledger(reports, tmp_path / "out")
    assert (tmp_path / "out" / "audit_ledger.json").exists()
    assert (tmp_path / "out" / "audit_ledger.md").exists()


def test_readonly_fixture_ledger_has_warning(tmp_path):
    result = build_audit_ledger("examples/dogfood_project_01_readonly_audit/expected", tmp_path)
    assert result["final_verdict"] == "accepted_with_warnings"


def test_p0_blocks(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "completion_truth_report.json", "invalid_claim")
    result = build_audit_ledger(reports, tmp_path / "out")
    assert result["blocking_issues"][0]["severity"] == "P0_blocker"


def test_p1_required_needs_fix(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "gate.result.json", "tool_unavailable")
    assert build_audit_ledger(reports, tmp_path / "out")["final_verdict"] == "needs_fix"


def test_p2_warning_accepted_with_warnings(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "completion_truth_report.json", "needs_strengthening")
    result = build_audit_ledger(reports, tmp_path / "out")
    assert result["non_blocking_warnings"][0]["severity"] == "P2_should_fix"


def test_p3_backlog_accepted_with_warnings(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "external_integration_report.json", "reference_only")
    result = build_audit_ledger(reports, tmp_path / "out")
    assert result["non_blocking_warnings"][0]["severity"] == "P3_backlog"


def test_invalid_claim_overrides_env(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "gate.result.json", "env_blocked")
    write_report(reports, "completion_truth_report.json", "invalid_claim")
    assert build_audit_ledger(reports, tmp_path / "out")["final_verdict"] == "invalid_claim"


def test_env_blocked_classification_has_next_action(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "env_dependency_report.json", "env_blocked")
    result = build_audit_ledger(reports, tmp_path / "out")
    issue = result["non_blocking_warnings"][0]
    assert issue["severity"] == "P2_should_fix"
    assert issue["next_action"]


def test_blocking_issue_has_next_action(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    write_report(reports, "gate.result.json", "failed")
    issue = build_audit_ledger(reports, tmp_path / "out")["blocking_issues"][0]
    assert issue["blocking"] is True
    assert issue["next_action"]
