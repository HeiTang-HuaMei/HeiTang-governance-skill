from heitang_governance.core import run_evidence_gate


def test_run_evidence_gate_writes_result(tmp_path):
    result = run_evidence_gate("pass", "python -c \"print('ok')\"", tmp_path)
    assert result["status"] == "passed"
    assert (tmp_path / "result.json").exists()
