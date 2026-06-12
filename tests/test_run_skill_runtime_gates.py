import json

from heitang_governance.guards.runtime_gates import run_skill


def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def test_all_six_runtime_gates_write_reports(tmp_path):
    state = tmp_path / "state"
    state.mkdir()
    write(state / "task_state.json", {"status": "running"})
    write(state / "scope_input.json", {})
    write(state / "implementation_input.json", {key: True for key in ["implementation", "entrypoint", "schema_contract", "tests", "runtime_evidence", "status_sync", "boundary"]})
    write(state / "evidence_input.json", {"status": "passed", "actual_status": "passed", "exitcode": 0, "log_or_report": True})
    write(state / "integration_input.json", {"claimed_level": "real_integration", "actual_level": "real_integration"})
    write(state / "pitfall_input.json", {"observed_pitfalls": []})
    out = tmp_path / "out"
    for skill in ["longrun-guard", "scope-plan-lock", "implementation-reality", "evidence-test-gate", "integration-boundary", "pitfall-memory"]:
        result = run_skill(skill, tmp_path, state, out)
        assert result["status"] in {"passed", "real_implementation"}
    assert len(list(out.glob("*_report.json"))) == 6


def test_runtime_blockers_are_detected(tmp_path):
    state = tmp_path / "state"
    state.mkdir()
    write(state / "task_state.json", {"status": "quota_exhausted"})
    write(state / "scope_input.json", {"requested_actions": ["v1.0 release"], "forbidden_scope": ["v1.0 release"]})
    write(state / "implementation_input.json", {"docs": True, "implementation": False})
    write(state / "evidence_input.json", {"status": "passed", "actual_status": "skipped", "exitcode": None, "log_or_report": False})
    write(state / "integration_input.json", {"claimed_level": "real_integration", "actual_level": "reference_only"})
    write(state / "pitfall_input.json", {"observed_pitfalls": ["oral_completion"]})
    assert run_skill("scope-plan-lock", tmp_path, state, tmp_path / "out")["status"] == "forbidden_scope_touched"
    assert run_skill("implementation-reality", tmp_path, state, tmp_path / "out")["status"] == "docs_only"
    assert run_skill("evidence-test-gate", tmp_path, state, tmp_path / "out")["status"] == "invalid_claim"
    assert run_skill("integration-boundary", tmp_path, state, tmp_path / "out")["status"] == "invalid_claim"
    assert run_skill("pitfall-memory", tmp_path, state, tmp_path / "out")["status"] == "blocked"
