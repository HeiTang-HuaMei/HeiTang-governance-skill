import json

from heitang_governance.cli import main


def test_cli_validate_report(capsys):
    code = main([
        "validate-report",
        "--report",
        "examples/dogfood_project_01_readonly_audit/expected/completion_truth_report.json",
        "--schema",
        "skills/heitang-codex-completion-auditor/schemas/completion_audit.schema.json",
    ])
    data = json.loads(capsys.readouterr().out)
    assert code == 0
    assert data["status"] == "passed"


def test_cli_build_audit_ledger(tmp_path, capsys):
    code = main(["build-audit-ledger", "--reports", "examples/dogfood_project_01_readonly_audit/expected", "--output", str(tmp_path)])
    data = json.loads(capsys.readouterr().out)
    assert code == 0
    assert data["final_verdict"] == "accepted_with_warnings"


def test_cli_workspace_memory_lock(tmp_path, capsys):
    code = main(["check-workspace-memory-lock", "--target", ".", "--output", str(tmp_path)])
    data = json.loads(capsys.readouterr().out)
    assert code == 0
    assert data["status"] == "passed"


def test_cli_core_ui_contract(tmp_path, capsys):
    code = main(["check-core-ui-contract", "--target", "examples/dogfood_project_01_readonly_audit/core_ui_contract", "--output", str(tmp_path)])
    data = json.loads(capsys.readouterr().out)
    assert code == 0
    assert data["status"] == "passed"
