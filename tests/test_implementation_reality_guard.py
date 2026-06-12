from heitang_governance.guards.implementation_reality_guard import evaluate_implementation


def test_readme_only_is_not_implementation():
    assert evaluate_implementation({"boundary": True})["status"] == "failed"


def test_all_reality_layers_pass():
    data = {key: True for key in ["implementation", "entrypoint", "schema_contract", "tests", "runtime_evidence", "status_sync", "boundary"]}
    assert evaluate_implementation(data)["status"] == "passed"
