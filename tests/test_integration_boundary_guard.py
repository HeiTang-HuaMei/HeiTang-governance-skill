from heitang_governance.guards.integration_boundary_guard import evaluate_integration


def test_reference_only_cannot_be_real_integration():
    result = evaluate_integration({"claimed_level": "real_integration", "actual_level": "reference_only"})
    assert result["status"] == "failed"


def test_static_ui_cannot_claim_runtime():
    result = evaluate_integration({"claimed_level": "reference_only", "actual_level": "reference_only", "ui_executable": True, "runtime_executable": False})
    assert result["status"] == "failed"
