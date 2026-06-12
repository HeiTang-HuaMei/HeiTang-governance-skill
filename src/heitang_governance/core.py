from __future__ import annotations

import json
import shlex
import shutil
import subprocess
import time
from pathlib import Path


COMPLETION_STATUSES = {
    "real_integration",
    "needs_strengthening",
    "reference_only",
    "stop_integration",
    "invalid_claim",
}

GATE_STATUSES = {
    "passed",
    "failed",
    "deferred",
    "env_blocked",
    "tool_unavailable",
    "baseline_reused",
    "invalid_claim",
    "not_impacted",
}

LONGRUN_FILES = {
    "current_task_state.json",
    "current_plan_lock.json",
    "heartbeat.jsonl",
    "resume_checkpoint.md",
    "last_safe_commit_point.md",
    "recovery_protocol.md",
}

VALID_LONGRUN_STATES = {"active", "interrupted", "recovered", "completed", "blocked"}


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _exists_any(target: Path, names: list[str]) -> bool:
    return any((target / name).exists() for name in names)


def _manifest(target: Path) -> dict:
    path = target / "governance_manifest.json"
    return read_json(path) if path.exists() else {}


def completion_layers(target: Path) -> dict:
    manifest = _manifest(target)
    layers = {
        "L1_docs": _exists_any(target, ["README.md", "report.md", "docs", "files.json"]),
        "L2_data": _exists_any(target, ["schema.json", "manifest.json", "governance_manifest.json", "ledger.json"]),
        "L3_implementation": _exists_any(target, ["src", "implementation.py", "module.py", "files.json"]),
        "L4_entrypoint": _exists_any(target, ["cli.py", "api.py", "ui.py", "provider_adapter.py", "entrypoints.json"]),
        "L5_tests": _exists_any(target, ["tests", "test_positive.json", "test_negative.json", "test_regression.json", "tests.json"]),
        "L6_evidence": _exists_any(target, ["evidence.json", "result.json", "smoke_output.txt", "validation_output.txt"]),
        "L7_governance": _exists_any(target, ["ledger.json", "audit.json", "registry.json", "current_plan_lock.json"]),
    }
    for name, value in manifest.get("layers", {}).items():
        if name in layers:
            layers[name] = bool(value)
    return layers


def audit_completion(target: Path, output: Path | None = None) -> dict:
    manifest = _manifest(target)
    layers = completion_layers(target)
    claim = manifest.get("claim", {})
    reasons: list[str] = []

    if claim.get("status") == "stop_integration" or manifest.get("risk") in {"license", "unverifiable", "boundary_uncontrolled"}:
        status = "stop_integration"
        reasons.append("Integration boundary is explicitly stopped or unverifiable.")
    elif claim.get("claimed_status") == "passed" and not layers["L6_evidence"]:
        status = "invalid_claim"
        reasons.append("Claim says passed but runtime evidence is missing.")
    elif claim.get("skipped_as_passed"):
        status = "invalid_claim"
        reasons.append("Skipped or deferred work was represented as passed.")
    elif all(layers.values()):
        status = "real_integration"
        reasons.append("All seven completion layers are present.")
    elif layers["L1_docs"] and layers["L2_data"] and not layers["L3_implementation"]:
        status = "reference_only"
        reasons.append("Documentation and data exist without implementation.")
    elif layers["L3_implementation"] and (not layers["L4_entrypoint"] or not layers["L5_tests"] or not layers["L6_evidence"]):
        status = "needs_strengthening"
        reasons.append("Implementation exists but entrypoint, tests, or evidence are incomplete.")
    elif layers["L1_docs"]:
        status = "reference_only"
        reasons.append("Only reference surfaces are present.")
    else:
        status = "invalid_claim"
        reasons.append("No verifiable completion evidence was found.")

    report = {"status": status, "layers": layers, "reasons": reasons, "target": str(target)}
    if output:
        write_json(output / "completion_truth_report.json", report)
        lines = ["# Completion Truth Report", "", f"Status: `{status}`", "", "## Layers"]
        lines.extend(f"- {name}: {value}" for name, value in layers.items())
        lines.extend(["", "## Reasons"])
        lines.extend(f"- {reason}" for reason in reasons)
        write_text(output / "completion_truth_report.md", "\n".join(lines) + "\n")
    return report


def init_longrun(output: Path, task_id: str = "task", item: str = "current-item") -> dict:
    output.mkdir(parents=True, exist_ok=True)
    state = {
        "task_id": task_id,
        "status": "active",
        "current_item": item,
        "next_action": "continue current item",
        "completed_steps": [],
        "pending_steps": [item],
        "known_blockers": [],
        "updated_at": int(time.time()),
    }
    write_json(output / "current_task_state.json", state)
    write_json(output / "current_plan_lock.json", {"task_id": task_id, "current_item": item, "locked": True})
    write_text(output / "heartbeat.jsonl", json.dumps({"phase": "init", "status": "active"}, ensure_ascii=False) + "\n")
    write_text(output / "resume_checkpoint.md", f"# Resume Checkpoint\n\nCurrent item: {item}\nNext action: continue current item\n")
    write_text(output / "last_safe_commit_point.md", "# Last Safe Commit Point\n\nNo commit point recorded yet.\n")
    write_text(output / "recovery_protocol.md", "# Recovery Protocol\n\nRead state, plan lock, heartbeat, checkpoint, then resume or mark blocked.\n")
    return validate_longrun(output)


def append_heartbeat(state_dir: Path, phase: str, status: str) -> dict:
    if status not in GATE_STATUSES and status not in VALID_LONGRUN_STATES:
        result = {"status": "invalid_claim", "reason": f"unknown status: {status}"}
        return result
    line = {"phase": phase, "status": status, "timestamp": int(time.time())}
    with (state_dir / "heartbeat.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(line, ensure_ascii=False) + "\n")
    return {"status": "passed", "heartbeat": line}


def validate_longrun(state_dir: Path) -> dict:
    missing = sorted(name for name in LONGRUN_FILES if not (state_dir / name).exists())
    errors: list[str] = []
    state: dict = {}
    lock: dict = {}

    if not missing:
        try:
            state = read_json(state_dir / "current_task_state.json")
            lock = read_json(state_dir / "current_plan_lock.json")
        except json.JSONDecodeError as exc:
            errors.append(f"invalid json: {exc}")

    for key in ["current_item", "next_action", "completed_steps", "pending_steps", "known_blockers"]:
        if state and key not in state:
            errors.append(f"missing state field: {key}")

    if state.get("status") and state["status"] not in VALID_LONGRUN_STATES:
        errors.append("invalid longrun status")
    if state and lock and state.get("current_item") != lock.get("current_item"):
        errors.append("plan_lock current_item conflicts with current_task_state")

    heartbeat = state_dir / "heartbeat.jsonl"
    if heartbeat.exists():
        lines = [line for line in heartbeat.read_text(encoding="utf-8").splitlines() if line.strip()]
        if not lines:
            errors.append("heartbeat is empty")
        for line in lines:
            try:
                json.loads(line)
            except json.JSONDecodeError:
                errors.append("heartbeat contains invalid jsonl")
                break

    checkpoint = state_dir / "resume_checkpoint.md"
    if checkpoint.exists() and "STALE" in checkpoint.read_text(encoding="utf-8"):
        errors.append("checkpoint is stale")

    status = "passed" if not missing and not errors else "failed"
    return {"status": status, "missing": missing, "errors": errors}


def _command_tool(command: str) -> str | None:
    try:
        parts = shlex.split(command, posix=False)
    except ValueError:
        return None
    return parts[0] if parts else None


def _strip_trailing(lines: list[str]) -> list[str]:
    return [line.rstrip() for line in lines]


def run_evidence_gate(
    name: str,
    command: str,
    output: Path,
    status: str | None = None,
    baseline_id: str | None = None,
    env_required: str | None = None,
) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    if status in {"deferred", "not_impacted"}:
        exitcode = 0
        log = [f"gate {status}"]
    elif status == "baseline_reused":
        exitcode = 0 if baseline_id else 1
        log = [f"baseline_id={baseline_id or 'missing'}"]
        status = "baseline_reused" if baseline_id else "invalid_claim"
    elif env_required and not (output / env_required).exists():
        exitcode = 0
        log = [f"missing env requirement: {env_required}"]
        status = "env_blocked"
    else:
        tool = _command_tool(command)
        if not tool or shutil.which(tool) is None:
            exitcode = 127
            log = [f"tool unavailable: {tool or command}"]
            status = "tool_unavailable"
        else:
            proc = subprocess.run(command, shell=True, text=True, capture_output=True)
            exitcode = proc.returncode
            log = ((proc.stdout or "") + (proc.stderr or "")).splitlines()
            status = "passed" if proc.returncode == 0 else "failed"

    log = _strip_trailing(log)
    result = {
        "name": name,
        "status": status,
        "exitcode": exitcode,
        "baseline_id": baseline_id,
        "log_head": log[:20],
        "log_tail": log[-20:],
    }
    write_text(output / f"{name}.log", "\n".join(log) + ("\n" if log else ""))
    write_text(output / f"{name}.exitcode", f"{exitcode}\n")
    write_json(output / f"{name}.result.json", result)
    write_json(output / "result.json", result)
    write_text(output / f"{name}.summary.md", gate_summary_markdown(result))
    return result


def gate_summary_markdown(result: dict) -> str:
    lines = ["# Evidence Gate Summary", "", f"Gate: `{result['name']}`", f"Status: `{result['status']}`", f"Exit code: `{result['exitcode']}`"]
    if result.get("baseline_id"):
        lines.append(f"Baseline: `{result['baseline_id']}`")
    lines.append("")
    lines.append("## Log Head")
    lines.extend(f"- {line}" for line in result.get("log_head", []))
    lines.append("")
    lines.append("## Log Tail")
    lines.extend(f"- {line}" for line in result.get("log_tail", []))
    return "\n".join(lines) + "\n"


def summarize_gate(gate_dir: Path) -> dict:
    result_files = sorted(gate_dir.glob("*.result.json"))
    results = [read_json(path) for path in result_files]
    blocking = [item for item in results if item["status"] in {"failed", "tool_unavailable", "invalid_claim"}]
    return {"status": "passed" if not blocking else "failed", "results": results, "blocking": blocking}


def judge_external_integration(target: Path, output: Path | None = None) -> dict:
    manifest = _manifest(target)
    layers = {
        "L1_registry": _exists_any(target, ["registry.json"]) or bool(manifest.get("registry")),
        "L2_contract_inclusion": _exists_any(target, ["integration_contract.json", "contract.json"]) or bool(manifest.get("contract")),
        "L3_capability_fusion": _exists_any(target, ["adapter.py", "capability_fusion.json"]) or bool(manifest.get("adapter")),
        "L4_full_runtime_integration": _exists_any(target, ["runtime_evidence.json", "evidence.json"]) or bool(manifest.get("runtime_evidence")),
    }
    checks = manifest.get("checks", {})
    if layers["L4_full_runtime_integration"] and not checks:
        checks = {"install": True, "import": True, "execute": True, "input": True, "output": True, "failure": True}
    reasons: list[str] = []

    if manifest.get("risk") in {"license", "unverifiable", "boundary_uncontrolled"}:
        status = "stop_integration"
        reasons.append("External boundary is not safe to integrate.")
    elif checks.get("rating_only") or checks.get("benchmark_only") or checks.get("template_only"):
        status = "reference_only"
        reasons.append("Rating, benchmark, or template is not runtime integration.")
    elif checks.get("needs_verification_stale"):
        status = "invalid_claim"
        reasons.append("needs_verification is stale and cannot be treated as integrated.")
    elif checks.get("missing_dependency"):
        status = "needs_strengthening"
        reasons.append("Missing dependency blocks runtime verification.")
    elif all(layers.values()) and checks.get("install") and checks.get("import") and checks.get("execute") and checks.get("input") and checks.get("output") and checks.get("failure"):
        status = "real_integration"
        reasons.append("Runtime install/import/execute/input/output/failure evidence is present.")
    elif layers["L3_capability_fusion"] and not layers["L4_full_runtime_integration"]:
        status = "needs_strengthening"
        reasons.append("Adapter exists without runtime evidence.")
    elif layers["L1_registry"] or layers["L2_contract_inclusion"]:
        status = "reference_only"
        reasons.append("Only registry or contract inclusion exists.")
    else:
        status = "invalid_claim"
        reasons.append("No external integration evidence found.")

    report = {"status": status, "layers": layers, "reasons": reasons}
    if output:
        write_json(output / "external_integration_report.json", report)
    return report


def plan_stability_gate(change_manifest: Path, output: Path) -> dict:
    manifest = read_json(change_manifest)
    changed_files = manifest.get("changed_files", [])
    release = bool(manifest.get("release_candidate"))
    impacts = []
    for file_name in changed_files:
        if file_name.startswith("docs/"):
            gate = "Fast Gate"
            status = "not_impacted"
        elif file_name.startswith("tests/"):
            gate = "Campaign Gate"
            status = "baseline_reused" if manifest.get("baseline_id") else "passed"
        else:
            gate = "Full Stability Gate" if release else "Campaign Gate"
            status = "passed"
        impacts.append({"file": file_name, "gate": gate, "status": status})
    plan = {
        "status": "passed",
        "baseline_id": manifest.get("baseline_id"),
        "chunked_full_gate": release and len(changed_files) > 5,
        "release_blocker_scan": release,
        "impacts": impacts,
    }
    write_json(output / "stability_gate_plan.json", plan)
    lines = ["# Stability Gate Plan", "", f"Release blocker scan: `{plan['release_blocker_scan']}`", ""]
    lines.extend(f"- {item['file']}: {item['gate']} / {item['status']}" for item in impacts)
    write_text(output / "stability_gate_plan.md", "\n".join(lines) + "\n")
    return plan


def check_truth_surface(target: Path, output: Path | None = None) -> dict:
    required = ["README.md", "README.zh-CN.md", "CHANGELOG.md", "docs/ROADMAP.md", "docs/LEDGER.md"]
    missing = [name for name in required if not (target / name).exists()]
    texts = {name: (target / name).read_text(encoding="utf-8") for name in required if (target / name).exists()}
    errors: list[str] = []
    combined = "\n".join(texts.values()).lower()

    if "release ready" in combined or "production ready" in combined or "stable" in combined:
        errors.append("stable/release-ready language is not allowed for v0.2 alpha.")
    if "skipped passed" in combined or "deferred passed" in combined:
        errors.append("skipped/deferred cannot be written as passed.")
    if "0.1.0" in texts.get("README.md", "").lower() or "0.1.0" in texts.get("README.zh-CN.md", "").lower():
        errors.append("hardcoded old version without v0.2 context.")
    if texts.get("README.md") and texts.get("README.zh-CN.md"):
        en_alpha = "dogfood-ready alpha" in texts["README.md"].lower()
        zh_alpha = "dogfood-ready alpha" in texts["README.zh-CN.md"].lower()
        if en_alpha != zh_alpha:
            errors.append("README and README.zh-CN status differ.")
    status = "passed" if not missing and not errors else "failed"
    result = {"status": status, "missing": missing, "errors": errors}
    if output:
        write_json(output / "truth_surface_report.json", result)
    return result
