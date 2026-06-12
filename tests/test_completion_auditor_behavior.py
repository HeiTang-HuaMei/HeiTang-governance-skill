from pathlib import Path

from heitang_governance.core import audit_completion


def test_real_completion_writes_reports(tmp_path):
    result = audit_completion(Path("examples/completion_audit/real_v2"), tmp_path)
    assert result["status"] == "real_integration"
    assert (tmp_path / "completion_truth_report.json").exists()
    assert (tmp_path / "completion_truth_report.md").exists()


def test_oral_completion_is_reference_only():
    assert audit_completion(Path("examples/completion_audit/oral_completion"))["status"] == "reference_only"


def test_docs_complete_without_code_is_reference_only():
    assert audit_completion(Path("examples/completion_audit/docs_complete"))["status"] == "reference_only"


def test_pseudo_real_without_evidence_needs_strengthening():
    assert audit_completion(Path("examples/completion_audit/pseudo_real_integration"))["status"] == "needs_strengthening"


def test_core_without_entrypoint_needs_strengthening():
    assert audit_completion(Path("examples/completion_audit/needs_strengthening"))["status"] == "needs_strengthening"


def test_invalid_claim_missing_evidence():
    assert audit_completion(Path("examples/false_completion_case"))["status"] == "invalid_claim"


def test_stop_integration_risk():
    assert audit_completion(Path("examples/completion_audit/stop_integration"))["status"] == "stop_integration"


def test_legacy_real_fixture_still_real():
    assert audit_completion(Path("examples/completion_audit/real_integration"))["status"] == "real_integration"


def test_empty_target_invalid(tmp_path):
    assert audit_completion(tmp_path)["status"] == "invalid_claim"


def test_layers_include_all_seven():
    result = audit_completion(Path("examples/completion_audit/real_v2"))
    assert len(result["layers"]) == 7
