from pathlib import Path

from heitang_governance.core import judge_external_integration


def test_real_runtime_integration(tmp_path):
    result = judge_external_integration(Path("examples/dogfood_project_01_n8n"), tmp_path)
    assert result["status"] == "real_integration"
    assert (tmp_path / "external_integration_report.json").exists()


def test_rating_only_reference():
    assert judge_external_integration(Path("examples/dogfood_project_01_anysearch"))["status"] == "reference_only"


def test_contract_only_reference():
    assert judge_external_integration(Path("examples/external_reference_only_case"))["status"] == "reference_only"


def test_adapter_without_runtime_needs_strengthening(tmp_path):
    (tmp_path / "adapter.py").write_text("", encoding="utf-8")
    assert judge_external_integration(tmp_path)["status"] == "needs_strengthening"


def test_missing_dependency_needs_strengthening(tmp_path):
    (tmp_path / "governance_manifest.json").write_text('{"checks":{"missing_dependency":true}}', encoding="utf-8")
    assert judge_external_integration(tmp_path)["status"] == "needs_strengthening"


def test_stale_verification_invalid(tmp_path):
    (tmp_path / "governance_manifest.json").write_text('{"checks":{"needs_verification_stale":true}}', encoding="utf-8")
    assert judge_external_integration(tmp_path)["status"] == "invalid_claim"


def test_license_risk_stop(tmp_path):
    (tmp_path / "governance_manifest.json").write_text('{"risk":"license"}', encoding="utf-8")
    assert judge_external_integration(tmp_path)["status"] == "stop_integration"


def test_empty_external_claim_invalid(tmp_path):
    assert judge_external_integration(tmp_path)["status"] == "invalid_claim"
