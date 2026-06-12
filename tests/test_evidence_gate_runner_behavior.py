import json

from heitang_governance.core import run_evidence_gate, summarize_gate


def test_exit_zero_passed(tmp_path):
    assert run_evidence_gate("ok", "python --version", tmp_path)["status"] == "passed"


def test_exit_nonzero_failed(tmp_path):
    result = run_evidence_gate("bad", "python -c \"raise SystemExit(2)\"", tmp_path)
    assert result["status"] == "failed"


def test_tool_unavailable(tmp_path):
    result = run_evidence_gate("missing", "definitely_missing_tool_heitang", tmp_path)
    assert result["status"] == "tool_unavailable"


def test_env_blocked(tmp_path):
    result = run_evidence_gate("env", "python --version", tmp_path, env_required="missing.env")
    assert result["status"] == "env_blocked"


def test_baseline_reused_requires_id(tmp_path):
    result = run_evidence_gate("base", "python --version", tmp_path, status="baseline_reused", baseline_id="b1")
    assert result["status"] == "baseline_reused"


def test_baseline_without_id_invalid(tmp_path):
    result = run_evidence_gate("base", "python --version", tmp_path, status="baseline_reused")
    assert result["status"] == "invalid_claim"


def test_deferred_not_passed(tmp_path):
    result = run_evidence_gate("later", "python --version", tmp_path, status="deferred")
    assert result["status"] == "deferred"


def test_utf8_json_loadable(tmp_path):
    run_evidence_gate("ok", "python --version", tmp_path)
    with (tmp_path / "ok.result.json").open(encoding="utf-8") as handle:
        assert json.load(handle)["name"] == "ok"


def test_log_has_no_trailing_whitespace(tmp_path):
    run_evidence_gate("log", "python -c \"print('x   ')\"", tmp_path)
    lines = (tmp_path / "log.log").read_text(encoding="utf-8").splitlines()
    assert all(line == line.rstrip() for line in lines)


def test_large_output_summary_is_head_tail(tmp_path):
    result = run_evidence_gate("big", "python -c \"[print(i) for i in range(60)]\"", tmp_path)
    assert len(result["log_head"]) == 20
    assert len(result["log_tail"]) == 20


def test_summarize_gate_blocks_invalid_claim(tmp_path):
    run_evidence_gate("base", "python --version", tmp_path, status="baseline_reused")
    assert summarize_gate(tmp_path)["status"] == "failed"
