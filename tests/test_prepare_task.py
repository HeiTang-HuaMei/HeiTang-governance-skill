import json

from heitang_governance.cli import main


def test_prepare_task_cli_generates_task_guard_and_test_plan(tmp_path, capsys):
    task = tmp_path / "task.json"
    task.write_text(json.dumps({"task_id": "t", "goal": "goal"}), encoding="utf-8")
    out = tmp_path / "out"
    assert main(["prepare-task", "--profile", "full", "--task-file", str(task), "--output", str(out)]) == 0
    capsys.readouterr()
    assert (out / "task_guard.json").exists()
    assert (out / "test_plan.json").exists()


def test_run_guard_profile_cli(tmp_path, capsys):
    task = tmp_path / "task.json"
    task.write_text(json.dumps({"task_id": "t", "goal": "goal"}), encoding="utf-8")
    assert main(["run-guard-profile", "--profile", "full", "--task-file", str(task), "--output", str(tmp_path / "out")]) == 1
    assert "needs_fix" in capsys.readouterr().out
    assert (tmp_path / "out" / "full_guard_report.json").exists()
