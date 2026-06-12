from __future__ import annotations

import argparse
import json
from pathlib import Path
from .exporter import export_skill
from .guards.guard_profile import get_profile
from .guards.task_lifecycle import before_complete, checkpoint_task, prepare_task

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
        return emit(prepare_task(args.profile, Path(args.task_file), Path(args.output)))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
