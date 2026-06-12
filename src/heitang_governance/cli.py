from __future__ import annotations

import argparse
import json
from pathlib import Path

from .core import (
    audit_completion,
    check_truth_surface,
    init_longrun,
    judge_external_integration,
    run_evidence_gate,
    validate_longrun,
)


def emit(data: dict) -> int:
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("status") in {"passed", "real_integration", "reference_only", "needs_strengthening"} else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="heitang-governance")
    sub = parser.add_subparsers(dest="action", required=True)

    audit = sub.add_parser("audit-completion")
    audit.add_argument("--target", required=True)

    init = sub.add_parser("init-longrun")
    init.add_argument("--target", required=True)

    validate = sub.add_parser("validate-longrun")
    validate.add_argument("--target", required=True)

    gate = sub.add_parser("run-evidence-gate")
    gate.add_argument("--name", required=True)
    gate.add_argument("--command", required=True)
    gate.add_argument("--output-dir", default=".evidence_gate")

    external = sub.add_parser("judge-external-integration")
    external.add_argument("--target", required=True)

    truth = sub.add_parser("check-truth-surface")
    truth.add_argument("--target", required=True)

    args = parser.parse_args(argv)
    if args.action == "audit-completion":
        return emit(audit_completion(Path(args.target)))
    if args.action == "init-longrun":
        return emit(init_longrun(Path(args.target)))
    if args.action == "validate-longrun":
        return emit(validate_longrun(Path(args.target)))
    if args.action == "run-evidence-gate":
        return emit(run_evidence_gate(args.name, args.command, Path(args.output_dir)))
    if args.action == "judge-external-integration":
        return emit(judge_external_integration(Path(args.target)))
    if args.action == "check-truth-surface":
        return emit(check_truth_surface(Path(args.target)))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
