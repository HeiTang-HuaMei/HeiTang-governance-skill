import json

from heitang_governance.cli import main


def test_cli_audit_completion_real(capsys):
    code = main(["audit-completion", "--target", "examples/completion_audit/real_integration"])
    data = json.loads(capsys.readouterr().out)
    assert code == 0
    assert data["status"] == "real_integration"


def test_cli_audit_completion_invalid_claim(capsys):
    code = main(["audit-completion", "--target", "examples/completion_audit/invalid_claim"])
    data = json.loads(capsys.readouterr().out)
    assert code == 1
    assert data["status"] == "invalid_claim"


def test_cli_longrun(tmp_path, capsys):
    assert main(["init-longrun", "--target", str(tmp_path)]) == 0
    capsys.readouterr()
    assert main(["validate-longrun", "--target", str(tmp_path)]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["status"] == "passed"


def test_cli_evidence_gate(tmp_path, capsys):
    code = main([
        "run-evidence-gate",
        "--name",
        "smoke",
        "--command",
        "python --version",
        "--output-dir",
        str(tmp_path),
    ])
    capsys.readouterr()
    data = json.loads((tmp_path / "result.json").read_text(encoding="utf-8"))
    assert code == 0
    assert data["exitcode"] == 0


def test_cli_external_integration(capsys):
    code = main(["judge-external-integration", "--target", "examples/external_integration/real"])
    data = json.loads(capsys.readouterr().out)
    assert code == 0
    assert data["status"] == "real_integration"


def test_cli_truth_surface(capsys):
    code = main(["check-truth-surface", "--target", "."])
    data = json.loads(capsys.readouterr().out)
    assert code == 0
    assert data["status"] == "passed"
