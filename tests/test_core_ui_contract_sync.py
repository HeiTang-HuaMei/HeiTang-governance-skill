import json

from heitang_governance.core import check_core_ui_contract


def write_json(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def make_chain(root, fixture_core_id="core-1", source_trace=True, claims_runtime=False, core_contract="static_display_only"):
    root.mkdir(parents=True, exist_ok=True)
    write_json(root / "core_evidence.json", {"id": "core-1", "contract": core_contract})
    write_json(root / "ui_fixture.json", {"id": "fixture-1", "core_evidence_id": fixture_core_id, "claims_runtime_executor": claims_runtime})
    write_json(root / "ui_asset_manifest.json", {"fixture_id": "fixture-1"})
    write_json(root / "display_contract.json", {"source_trace": ["core-1"] if source_trace else []})


def test_valid_chain_passes(tmp_path):
    make_chain(tmp_path)
    assert check_core_ui_contract(tmp_path)["status"] == "passed"


def test_stale_ui_fixture_fails(tmp_path):
    make_chain(tmp_path, fixture_core_id="old")
    assert check_core_ui_contract(tmp_path)["status"] == "failed"


def test_missing_source_trace_fails(tmp_path):
    make_chain(tmp_path, source_trace=False)
    assert check_core_ui_contract(tmp_path)["status"] == "failed"


def test_runtime_claim_on_static_core_invalid(tmp_path):
    make_chain(tmp_path, claims_runtime=True)
    assert check_core_ui_contract(tmp_path)["status"] == "invalid_claim"


def test_runtime_claim_allowed_by_core_passes(tmp_path):
    make_chain(tmp_path, claims_runtime=True, core_contract="allows_execution")
    assert check_core_ui_contract(tmp_path)["status"] == "passed"


def test_missing_required_file_fails(tmp_path):
    make_chain(tmp_path)
    (tmp_path / "ui_asset_manifest.json").unlink()
    assert check_core_ui_contract(tmp_path)["status"] == "failed"


def test_report_outputs_files(tmp_path):
    make_chain(tmp_path / "target")
    out = tmp_path / "out"
    check_core_ui_contract(tmp_path / "target", out)
    assert (out / "core_ui_contract_sync_report.json").exists()
    assert (out / "core_ui_contract_sync_report.md").exists()


def test_readonly_fixture_passes():
    assert check_core_ui_contract("examples/dogfood_project_01_readonly_audit/core_ui_contract")["status"] == "passed"
