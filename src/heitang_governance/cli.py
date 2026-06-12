from __future__ import annotations

import argparse
import json
from pathlib import Path
from .exporter import export_skill
from .guards.guard_profile import get_profile
from .guards.runtime_gates import full_guard_profile, plan_tests, run_skill
from .guards.task_lifecycle import before_complete, checkpoint_task, prepare_task
from .longrun import approve as longrun_approve
from .longrun import config as longrun_config
from .longrun import resume as resume_longrun
from .longrun import start as start_longrun
from .longrun import status as longrun_status
from .project_setup import init_project, verify_project_governance

from .core import (
    append_heartbeat,
    audit_completion,
    build_audit_ledger,
    check_core_ui_contract,
    check_release_scope,
    check_truth_surface,
    check_version_consistency,
    check_workspace_memory_lock,
    classify_env_dependency,
    init_longrun,
    judge_external_integration,
    plan_stability_gate,
    run_evidence_gate,
    summarize_gate,
    validate_report,
    validate_longrun,
)


OK_STATUSES = {
    "passed",
    "real_integration",
    "reference_only",
    "needs_strengthening",
    "deferred",
    "env_blocked",
    "baseline_reused",
    "not_impacted",
}


def emit(data: dict) -> int:
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("status") in OK_STATUSES else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="heitang-governance")
    sub = parser.add_subparsers(dest="action", required=True)

    audit = sub.add_parser("audit-completion")
    audit.add_argument("--target", required=True)
    audit.add_argument("--output")

    init = sub.add_parser("init-longrun")
    init.add_argument("--task-id", default="task")
    init.add_argument("--item", default="current-item")
    init.add_argument("--output")
    init.add_argument("--target")

    validate = sub.add_parser("validate-longrun")
    validate.add_argument("--state-dir")
    validate.add_argument("--target")

    heartbeat = sub.add_parser("append-heartbeat")
    heartbeat.add_argument("--state-dir", required=True)
    heartbeat.add_argument("--phase", required=True)
    heartbeat.add_argument("--status", required=True)

    gate = sub.add_parser("run-evidence-gate")
    gate.add_argument("--name", required=True)
    gate.add_argument("--command", required=True)
    gate.add_argument("--output")
    gate.add_argument("--output-dir")
    gate.add_argument("--status")
    gate.add_argument("--baseline-id")
    gate.add_argument("--env-required")

    summarize = sub.add_parser("summarize-gate")
    summarize.add_argument("--gate-dir", required=True)

    external = sub.add_parser("judge-external-integration")
    external.add_argument("--target", required=True)
    external.add_argument("--output")

    stability = sub.add_parser("plan-stability-gate")
    stability.add_argument("--change-manifest", required=True)
    stability.add_argument("--output", required=True)

    truth = sub.add_parser("check-truth-surface")
    truth.add_argument("--target", required=True)
    truth.add_argument("--output")

    report = sub.add_parser("validate-report")
    report.add_argument("--report", required=True)
    report.add_argument("--schema", required=True)

    ledger = sub.add_parser("build-audit-ledger")
    ledger.add_argument("--reports", required=True)
    ledger.add_argument("--output", required=True)

    memory = sub.add_parser("check-workspace-memory-lock")
    memory.add_argument("--target", required=True)
    memory.add_argument("--output")

    core_ui = sub.add_parser("check-core-ui-contract")
    core_ui.add_argument("--target", required=True)
    core_ui.add_argument("--output")

    env = sub.add_parser("classify-env-dependency")
    env.add_argument("--target", required=True)
    env.add_argument("--output")

    release = sub.add_parser("check-release-scope")
    release.add_argument("--target", required=True)
    release.add_argument("--output")

    version = sub.add_parser("check-version-consistency")
    version.add_argument("--target", required=True)
    version.add_argument("--output")

    export = sub.add_parser("export-skill")
    export.add_argument("--target", choices=["codex", "claude", "claude-code", "generic", "all"], required=True)
    export.add_argument("--output", required=True)

    prepare = sub.add_parser("prepare-task")
    prepare.add_argument("--profile", default="full")
    prepare.add_argument("--task-file", required=True)
    prepare.add_argument("--output", required=True)

    checkpoint = sub.add_parser("checkpoint-task")
    checkpoint.add_argument("--task-state", required=True)
    checkpoint.add_argument("--stage", required=True)

    complete = sub.add_parser("before-complete")
    complete.add_argument("--task-state", required=True)

    guard_profile = sub.add_parser("run-guard-profile")
    guard_profile.add_argument("--profile", default="full")
    guard_profile.add_argument("--task-file", required=True)
    guard_profile.add_argument("--output", required=True)
    guard_profile.add_argument("--target")

    run_skill_parser = sub.add_parser("run-skill")
    run_skill_parser.add_argument("--skill", choices=["longrun-guard", "scope-plan-lock", "implementation-reality", "evidence-test-gate", "integration-boundary", "pitfall-memory"], required=True)
    run_skill_parser.add_argument("--target", required=True)
    run_skill_parser.add_argument("--task-state", required=True)
    run_skill_parser.add_argument("--output", required=True)

    lock_scope = sub.add_parser("lock-scope")
    lock_scope.add_argument("--task-file", required=True)
    lock_scope.add_argument("--output", required=True)

    check_scope = sub.add_parser("check-scope")
    check_scope.add_argument("--task-state", required=True)
    check_scope.add_argument("--output", required=True)

    verify_impl = sub.add_parser("verify-implementation")
    verify_impl.add_argument("--target", required=True)
    verify_impl.add_argument("--claim-file", required=True)
    verify_impl.add_argument("--output", required=True)

    plan_tests_parser = sub.add_parser("plan-tests")
    plan_tests_parser.add_argument("--target", required=True)
    plan_tests_parser.add_argument("--change-manifest", required=True)
    plan_tests_parser.add_argument("--output", required=True)

    verify_test = sub.add_parser("verify-test-report")
    verify_test.add_argument("--report", required=True)

    classify_integration = sub.add_parser("classify-integration")
    classify_integration.add_argument("--target", required=True)
    classify_integration.add_argument("--evidence", required=True)
    classify_integration.add_argument("--output", required=True)

    verify_integration = sub.add_parser("verify-integration-claim")
    verify_integration.add_argument("--claim-file", required=True)
    verify_integration.add_argument("--evidence", required=True)
    verify_integration.add_argument("--output", required=True)

    list_pitfalls = sub.add_parser("list-pitfalls")

    explain_pitfall = sub.add_parser("explain-pitfall")
    explain_pitfall.add_argument("--id", required=True)

    check_pitfalls = sub.add_parser("check-pitfalls")
    check_pitfalls.add_argument("--task-file", required=True)
    check_pitfalls.add_argument("--task-state", required=True)
    check_pitfalls.add_argument("--output", required=True)

    start_lr = sub.add_parser("start-longrun")
    start_lr.add_argument("--target", required=True)
    start_lr.add_argument("--platform", choices=["codex", "claude-code"], required=True)
    start_lr.add_argument("--task-file", required=True)
    start_lr.add_argument("--profile", default="full")

    resume_lr = sub.add_parser("resume-longrun")
    resume_lr.add_argument("--session", required=True)

    status_lr = sub.add_parser("longrun-status")
    status_lr.add_argument("--session", required=True)

    approve_lr = sub.add_parser("longrun-approve")
    approve_lr.add_argument("--session", required=True)
    approve_lr.add_argument("--request", required=True)

    config_lr = sub.add_parser("longrun-config")
    config_lr.add_argument("--target", required=True)

    project_init = sub.add_parser("init-project")
    project_init.add_argument("--target", required=True)
    project_init.add_argument("--platform", choices=["codex", "claude-code"], required=True)
    project_init.add_argument("--profile", default="full")
    project_init.add_argument("--dry-run", action="store_true")
    project_init.add_argument("--apply", action="store_true")

    project_verify = sub.add_parser("verify-project-governance")
    project_verify.add_argument("--target", required=True)
    project_verify.add_argument("--output")

    args = parser.parse_args(argv)
    if args.action == "audit-completion":
        return emit(audit_completion(Path(args.target), Path(args.output) if args.output else None))
    if args.action == "init-longrun":
        output = args.output or args.target
        return emit(init_longrun(Path(output), args.task_id, args.item))
    if args.action == "validate-longrun":
        state_dir = args.state_dir or args.target
        return emit(validate_longrun(Path(state_dir)))
    if args.action == "append-heartbeat":
        return emit(append_heartbeat(Path(args.state_dir), args.phase, args.status))
    if args.action == "run-evidence-gate":
        output = args.output or args.output_dir or ".evidence_gate"
        return emit(run_evidence_gate(args.name, args.command, Path(output), args.status, args.baseline_id, args.env_required))
    if args.action == "summarize-gate":
        return emit(summarize_gate(Path(args.gate_dir)))
    if args.action == "judge-external-integration":
        return emit(judge_external_integration(Path(args.target), Path(args.output) if args.output else None))
    if args.action == "plan-stability-gate":
        return emit(plan_stability_gate(Path(args.change_manifest), Path(args.output)))
    if args.action == "check-truth-surface":
        return emit(check_truth_surface(Path(args.target), Path(args.output) if args.output else None))
    if args.action == "validate-report":
        return emit(validate_report(Path(args.report), Path(args.schema)))
    if args.action == "build-audit-ledger":
        return emit(build_audit_ledger(Path(args.reports), Path(args.output)))
    if args.action == "check-workspace-memory-lock":
        return emit(check_workspace_memory_lock(Path(args.target), Path(args.output) if args.output else None))
    if args.action == "check-core-ui-contract":
        return emit(check_core_ui_contract(Path(args.target), Path(args.output) if args.output else None))
    if args.action == "classify-env-dependency":
        return emit(classify_env_dependency(Path(args.target), Path(args.output) if args.output else None))
    if args.action == "check-release-scope":
        return emit(check_release_scope(Path(args.target), Path(args.output) if args.output else None))
    if args.action == "check-version-consistency":
        return emit(check_version_consistency(Path(args.target), Path(args.output) if args.output else None))
    if args.action == "export-skill":
        return emit(export_skill(args.target, Path(args.output)))
    if args.action == "prepare-task":
        return emit(prepare_task(args.profile, Path(args.task_file), Path(args.output)))
    if args.action == "checkpoint-task":
        return emit(checkpoint_task(Path(args.task_state), args.stage))
    if args.action == "before-complete":
        return emit(before_complete(Path(args.task_state)))
    if args.action == "run-guard-profile":
        if get_profile(args.profile)["status"] != "passed":
            return emit(get_profile(args.profile))
        target = Path(args.target) if args.target else Path(args.task_file).parent
        return emit(full_guard_profile(target, Path(args.task_file), Path(args.output)))
    if args.action == "run-skill":
        return emit(run_skill(args.skill, Path(args.target), Path(args.task_state), Path(args.output)))
    if args.action == "lock-scope":
        output = Path(args.output)
        result = prepare_task("full", Path(args.task_file), output)
        return emit({"status": result["status"], "output": str(output), "reports": ["scope_plan_lock_report.json", "allowed_scope.md", "forbidden_scope.md", "next_allowed_stage.md"]})
    if args.action == "check-scope":
        return emit(run_skill("scope-plan-lock", Path(args.task_state), Path(args.task_state), Path(args.output)))
    if args.action == "verify-implementation":
        return emit(run_skill("implementation-reality", Path(args.target), Path(args.output), Path(args.output)))
    if args.action == "plan-tests":
        return emit(plan_tests(Path(args.target), Path(args.change_manifest), Path(args.output)))
    if args.action == "verify-test-report":
        data = json.loads(Path(args.report).read_text(encoding="utf-8"))
        return emit({"status": "passed" if data.get("status") == "passed" and data.get("exitcode") is not None else "invalid_claim", "report": args.report})
    if args.action == "classify-integration":
        return emit(run_skill("integration-boundary", Path(args.target), Path(args.evidence), Path(args.output)))
    if args.action == "verify-integration-claim":
        return emit(run_skill("integration-boundary", Path(args.evidence), Path(args.evidence), Path(args.output)))
    if args.action == "list-pitfalls":
        from .guards.pitfall_memory_guard import pitfall_rules
        return emit({"status": "passed", "pitfalls": pitfall_rules()})
    if args.action == "explain-pitfall":
        path = Path("pitfalls") / f"{args.id}.md"
        return emit({"status": "passed" if path.exists() else "invalid_claim", "pitfall_id": args.id, "text": path.read_text(encoding="utf-8") if path.exists() else ""})
    if args.action == "check-pitfalls":
        return emit(run_skill("pitfall-memory", Path(args.task_file).parent, Path(args.task_state), Path(args.output)))
    if args.action == "start-longrun":
        return emit(start_longrun(Path(args.target), args.platform, Path(args.task_file), args.profile))
    if args.action == "resume-longrun":
        return emit(resume_longrun(Path(args.session)))
    if args.action == "longrun-status":
        return emit(longrun_status(Path(args.session)))
    if args.action == "longrun-approve":
        return emit(longrun_approve(Path(args.session), args.request))
    if args.action == "longrun-config":
        return emit(longrun_config(Path(args.target)))
    if args.action == "init-project":
        if args.apply and args.dry_run:
            return emit({"status": "invalid", "errors": ["choose either --dry-run or --apply"]})
        return emit(init_project(Path(args.target), args.platform, args.profile, apply=args.apply))
    if args.action == "verify-project-governance":
        return emit(verify_project_governance(Path(args.target), Path(args.output) if args.output else None))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
