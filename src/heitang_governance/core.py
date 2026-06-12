from __future__ import annotations

import json
import shlex
import shutil
import subprocess
import time
import tomllib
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

LEDGER_VERDICTS = {
    "accepted",
    "accepted_with_warnings",
    "needs_fix",
    "blocked_by_environment",
    "invalid_claim",
}

SEVERITIES = {"P0_blocker", "P1_required", "P2_should_fix", "P3_backlog", "info"}


def read_json(path: Path) -> dict:
    path = Path(path)
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def validate_report(report: Path, schema: Path) -> dict:
    report = Path(report)
    schema = Path(schema)
    data = read_json(report)
    spec = read_json(schema)
    errors = _validate_schema_node(data, spec, "$")
    errors.extend(_validate_governance_semantics(data))
    return {"status": "passed" if not errors else "failed", "errors": errors}


def _validate_schema_node(value: object, spec: dict, path: str) -> list[str]:
    errors: list[str] = []
    expected_type = spec.get("type")
    if expected_type and not _matches_type(value, expected_type):
        errors.append(f"{path}: expected {expected_type}")
        return errors

    if "enum" in spec and value not in spec["enum"]:
        errors.append(f"{path}: invalid enum value {value!r}")

    if isinstance(value, dict):
        for key in spec.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing required field {key}")
        properties = spec.get("properties", {})
        for key, child_spec in properties.items():
            if key in value:
                errors.extend(_validate_schema_node(value[key], child_spec, f"{path}.{key}"))

    if isinstance(value, list) and "items" in spec:
        for index, item in enumerate(value):
            errors.extend(_validate_schema_node(item, spec["items"], f"{path}[{index}]"))

    return errors


def _matches_type(value: object, expected_type: str) -> bool:
    if expected_type == "object":
        return isinstance(value, dict)
    if expected_type == "array":
        return isinstance(value, list)
    if expected_type == "string":
        return isinstance(value, str)
    if expected_type == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected_type == "boolean":
        return isinstance(value, bool)
    if expected_type == "number":
        return isinstance(value, int | float) and not isinstance(value, bool)
    return True


def _validate_governance_semantics(data: dict) -> list[str]:
    errors: list[str] = []
    if data.get("status") == "passed":
        text = json.dumps(data, ensure_ascii=False).lower()
        for marker in ["skipped", "deferred", "env_blocked"]:
            if marker in text:
                errors.append(f"passed report contains non-passed marker: {marker}")
    if data.get("status") == "baseline_reused" and not data.get("baseline_id"):
        errors.append("baseline_reused requires baseline_id")
    return errors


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

    if _has_positive_release_claim(combined):
        errors.append("release-ready language is not allowed for alpha.")
    if "skipped passed" in combined or "deferred passed" in combined:
        errors.append("skipped/deferred cannot be written as passed.")
    if "0.1.0" in texts.get("README.md", "").lower() or "0.1.0" in texts.get("README.zh-CN.md", "").lower():
        errors.append("hardcoded old version without v0.2 context.")
    if texts.get("README.md") and texts.get("README.zh-CN.md"):
        en_alpha = "dogfood-ready alpha" in texts["README.md"].lower() or "auditable-loop alpha" in texts["README.md"].lower()
        zh_alpha = "dogfood-ready alpha" in texts["README.zh-CN.md"].lower() or "auditable-loop alpha" in texts["README.zh-CN.md"].lower()
        if en_alpha != zh_alpha:
            errors.append("README and README.zh-CN status differ.")
    status = "passed" if not missing and not errors else "failed"
    result = {"status": status, "missing": missing, "errors": errors}
    if output:
        write_json(output / "truth_surface_report.json", result)
    return result


def build_audit_ledger(reports_dir: Path, output: Path) -> dict:
    reports_dir = Path(reports_dir)
    output = Path(output)
    report_paths = sorted(reports_dir.rglob("*.json"))
    reports = []
    blocking: list[dict] = []
    warnings: list[dict] = []
    env_only = False

    for path in report_paths:
        if path.name == "audit_ledger.json":
            continue
        data = read_json(path)
        status = data.get("status")
        reports.append({"path": str(path), "status": status})
        issue = _issue_from_report(path, data)
        if status == "invalid_claim":
            blocking.append(issue)
        elif status in {"failed", "stop_integration", "tool_unavailable"}:
            blocking.append(issue)
        elif status == "env_blocked":
            env_only = True
            warnings.append(issue)
        elif status in {"needs_strengthening", "reference_only", "deferred", "baseline_reused", "not_impacted"}:
            warnings.append(issue)

    statuses = {item["status"] for item in reports}
    all_issues = blocking + warnings
    if "invalid_claim" in statuses:
        verdict = "invalid_claim"
    elif any(issue["severity"] == "P0_blocker" for issue in all_issues):
        verdict = "needs_fix"
    elif any(issue["severity"] == "P1_required" for issue in all_issues):
        verdict = "needs_fix"
    elif statuses and statuses <= {"env_blocked"}:
        verdict = "blocked_by_environment"
    elif env_only and statuses <= {"passed", "env_blocked"}:
        verdict = "blocked_by_environment"
    elif warnings:
        verdict = "accepted_with_warnings"
    else:
        verdict = "accepted"

    ledger = {
        "project_id": "heitang-codex-governance-skills",
        "audit_id": f"audit-{int(time.time())}",
        "target_path": str(reports_dir),
        "skills_invoked": _skills_from_reports(reports),
        "reports": reports,
        "final_verdict": verdict,
        "blocking_issues": blocking,
        "non_blocking_warnings": warnings,
        "evidence_paths": [item["path"] for item in reports],
        "status_taxonomy": sorted(GATE_STATUSES | COMPLETION_STATUSES | LEDGER_VERDICTS),
        "generated_at": int(time.time()),
    }
    write_json(output / "audit_ledger.json", ledger)
    lines = ["# Audit Ledger", "", f"Final verdict: `{verdict}`", "", "## Reports"]
    lines.extend(f"- {item['path']}: {item['status']}" for item in reports)
    write_text(output / "audit_ledger.md", "\n".join(lines) + "\n")
    return {"status": "passed" if verdict in {"accepted", "accepted_with_warnings"} else verdict, **ledger}


def _issue_from_report(path: Path, data: dict) -> dict:
    status = data.get("status", "unknown")
    severity_map = {
        "invalid_claim": "P0_blocker",
        "failed": "P1_required",
        "stop_integration": "P1_required",
        "tool_unavailable": "P1_required",
        "env_blocked": "P2_should_fix",
        "dependency_missing": "P1_required",
        "optional_backend_blocked": "P3_backlog",
        "needs_strengthening": "P2_should_fix",
        "reference_only": "P3_backlog",
        "deferred": "P3_backlog",
        "baseline_reused": "info",
        "not_impacted": "info",
    }
    blocking = status in {"invalid_claim", "failed", "stop_integration", "tool_unavailable", "dependency_missing"}
    next_action = {
        "invalid_claim": "Correct the claim or add missing evidence before continuing.",
        "failed": "Inspect the failing gate and fix the code or test.",
        "stop_integration": "Stop integration work until boundary risk is resolved.",
        "tool_unavailable": "Install or document the missing tool before rerun.",
        "env_blocked": "Resolve environment access or mark the gate explicitly deferred.",
        "dependency_missing": "Install or document the required dependency.",
        "optional_backend_blocked": "Keep optional backend disabled or add optional evidence.",
        "needs_strengthening": "Add missing entrypoint, test, or runtime evidence.",
        "reference_only": "Keep as reference or add runtime integration evidence.",
        "deferred": "Record due stage and revisit before release scope closes.",
        "baseline_reused": "Keep baseline id linked to the gate summary.",
        "not_impacted": "No action unless impact map changes.",
    }.get(status, "Review the source report.")
    return {
        "severity": severity_map.get(status, "info"),
        "owner": data.get("owner", "codex"),
        "next_action": data.get("next_action", next_action),
        "blocking": blocking,
        "due_stage": data.get("due_stage", "before_completion" if blocking else "before_release"),
        "source_report": path.name,
        "evidence_path": str(path),
        "status": status,
    }


def _skills_from_reports(reports: list[dict]) -> list[str]:
    skills = set()
    for item in reports:
        name = Path(item["path"]).name
        if "completion_truth" in name:
            skills.add("completion_auditor")
        elif "result" in name:
            skills.add("evidence_gate_runner")
        elif "truth_surface" in name:
            skills.add("truth_surface_sync")
        elif "external_integration" in name:
            skills.add("external_integration_judge")
        elif "workspace_memory" in name:
            skills.add("workspace_memory_lock")
        elif "core_ui_contract" in name:
            skills.add("core_ui_contract_sync")
    return sorted(skills)


def check_workspace_memory_lock(target: Path, output: Path | None = None) -> dict:
    target = Path(target)
    output = Path(output) if output else None
    required = {
        "AGENTS.md": target / "AGENTS.md",
        "README.md": target / "README.md",
        "docs/LEDGER.md": target / "docs" / "LEDGER.md",
        "docs/ROADMAP.md": target / "docs" / "ROADMAP.md",
        "docs/PROJECT_POSITIONING.md": target / "docs" / "PROJECT_POSITIONING.md",
    }
    missing = [name for name, path in required.items() if not path.exists()]
    errors: list[str] = []
    warnings: list[str] = []
    texts = []
    for path in required.values():
        if path.exists():
            texts.append(path.read_text(encoding="utf-8"))
    combined = "\n".join(texts).lower()
    if "mvp only" in combined or "mvp-only" in combined:
        errors.append("stale MVP-only wording found")
    if _has_positive_release_claim(combined):
        errors.append("contradictory release/stable wording found")
    if "docs/project_positioning.md" not in combined and "project positioning" not in combined:
        warnings.append("rules do not clearly point to canonical governance docs")

    if missing:
        status = "failed"
    elif errors:
        status = "needs_fix"
    elif warnings:
        status = "passed"
    else:
        status = "passed"
    result = {"status": status, "missing": missing, "errors": errors, "warnings": warnings}
    if output:
        write_json(output / "workspace_memory_lock_report.json", result)
        lines = ["# Workspace Memory Lock Report", "", f"Status: `{status}`", "", "## Errors"]
        lines.extend(f"- {item}" for item in errors)
        lines.extend(["", "## Warnings"])
        lines.extend(f"- {item}" for item in warnings)
        write_text(output / "workspace_memory_lock_report.md", "\n".join(lines) + "\n")
    return result


def _has_positive_release_claim(text: str) -> bool:
    blocked = ["release ready", "production ready", "github ready"]
    normalized = text.replace("\n", ". ")
    for sentence in normalized.split("."):
        if "not " in sentence or "不是" in sentence:
            continue
        if any(phrase in sentence for phrase in blocked):
            return True
    return False


def check_core_ui_contract(target: Path, output: Path | None = None) -> dict:
    target = Path(target)
    output = Path(output) if output else None
    required = {
        "core_evidence": target / "core_evidence.json",
        "ui_fixture": target / "ui_fixture.json",
        "ui_asset_manifest": target / "ui_asset_manifest.json",
        "display_contract": target / "display_contract.json",
    }
    missing = [name for name, path in required.items() if not path.exists()]
    errors: list[str] = []
    if missing:
        result = {"status": "failed", "missing": missing, "errors": errors}
    else:
        core = read_json(required["core_evidence"])
        fixture = read_json(required["ui_fixture"])
        asset = read_json(required["ui_asset_manifest"])
        display = read_json(required["display_contract"])
        if fixture.get("core_evidence_id") != core.get("id"):
            errors.append("UI fixture references stale core evidence id")
        if asset.get("fixture_id") != fixture.get("id"):
            errors.append("UI asset manifest references stale fixture id")
        if not display.get("source_trace"):
            errors.append("display contract missing source_trace")
        if fixture.get("claims_runtime_executor") and core.get("contract") == "static_display_only":
            errors.append("UI claims runtime executor but core contract allows only static display")
        status = "invalid_claim" if any("runtime executor" in item for item in errors) else ("failed" if errors else "passed")
        result = {"status": status, "missing": missing, "errors": errors}
    if output:
        write_json(output / "core_ui_contract_sync_report.json", result)
        lines = ["# Core UI Contract Sync Report", "", f"Status: `{result['status']}`", "", "## Errors"]
        lines.extend(f"- {item}" for item in result["errors"])
        write_text(output / "core_ui_contract_sync_report.md", "\n".join(lines) + "\n")
    return result


def classify_env_dependency(target: Path, output: Path | None = None) -> dict:
    target = Path(target)
    output = Path(output) if output else None
    command = read_json(target / "command_result.json") if (target / "command_result.json").exists() else {}
    environment = read_json(target / "environment_manifest.json") if (target / "environment_manifest.json").exists() else {}
    dependencies = read_json(target / "dependency_manifest.json") if (target / "dependency_manifest.json").exists() else {}
    tooling = read_json(target / "tooling_report.json") if (target / "tooling_report.json").exists() else {}
    reasons: list[str] = []

    claimed = command.get("claimed_status")
    exitcode = command.get("exitcode", 0)
    if claimed == "passed" and command.get("deferred"):
        status = "deferred"
        reasons.append("Deferred command cannot be claimed as passed.")
    elif not tooling.get("tool_exists", True):
        status = "tool_unavailable"
        reasons.append("Command tool is unavailable.")
    elif dependencies.get("required_missing"):
        status = "dependency_missing"
        reasons.append("Required dependency is missing.")
    elif dependencies.get("optional_missing"):
        status = "optional_backend_blocked"
        reasons.append("Optional backend dependency is missing.")
    elif environment.get("permission_blocked") or environment.get("network_blocked") or environment.get("download_blocked"):
        status = "env_blocked"
        reasons.append("Environment permissions, network, or download access blocked validation.")
    elif command.get("deferred"):
        status = "deferred"
        reasons.append("Command was explicitly deferred.")
    elif exitcode != 0:
        status = "code_failed"
        reasons.append("Command failed without environment blocker evidence.")
    else:
        status = "passed"
        reasons.append("Command completed without dependency or environment blockers.")

    result = {"status": status, "reasons": reasons, "exitcode": exitcode}
    if output:
        write_json(output / "env_dependency_report.json", result)
        lines = ["# Env Dependency Report", "", f"Status: `{status}`", "", "## Reasons"]
        lines.extend(f"- {reason}" for reason in reasons)
        write_text(output / "env_dependency_report.md", "\n".join(lines) + "\n")
    return result


def check_release_scope(target: Path, output: Path | None = None) -> dict:
    target = Path(target)
    output = Path(output) if output else None
    version = read_json(target / "version_plan.json") if (target / "version_plan.json").exists() else {}
    lock = read_json(target / "release_scope_lock.json") if (target / "release_scope_lock.json").exists() else {}
    change = read_json(target / "change_manifest.json") if (target / "change_manifest.json").exists() else {}
    roadmap = read_json(target / "roadmap_state.json") if (target / "roadmap_state.json").exists() else {}
    errors: list[str] = []
    warnings: list[str] = []

    stage = version.get("stage", "alpha")
    changes = change.get("changes", [])
    if lock.get("scope_id") and version.get("scope_id") and lock["scope_id"] != version["scope_id"]:
        errors.append("scope lock does not match version plan")
    if stage in {"candidate", "release"} and any(item.get("type") == "new_feature" for item in changes):
        errors.append("new runtime feature added during release scope")
    if any(item.get("type") == "hardening" and item.get("declared_as") == "new_feature" for item in changes):
        warnings.append("hardening change declared as new feature")
    if stage == "stable" and roadmap.get("state") == "candidate":
        errors.append("stable/candidate wording mismatch")
    if version.get("release_ready") and not version.get("gate_evidence"):
        errors.append("release ready claim lacks gate evidence")
    if version.get("release_ready") and roadmap.get("open_blockers"):
        errors.append("open blockers remain before tag/release")

    if any("new runtime feature" in item for item in errors):
        status = "invalid_scope"
    elif any("release ready claim" in item for item in errors):
        status = "invalid_claim"
    elif errors:
        status = "needs_fix"
    elif warnings:
        status = "accepted_with_warnings"
    else:
        status = "passed"
    result = {"status": status, "errors": errors, "warnings": warnings}
    if output:
        write_json(output / "release_scope_report.json", result)
        lines = ["# Release Scope Report", "", f"Status: `{status}`", "", "## Errors"]
        lines.extend(f"- {item}" for item in errors)
        lines.extend(["", "## Warnings"])
        lines.extend(f"- {item}" for item in warnings)
        write_text(output / "release_scope_report.md", "\n".join(lines) + "\n")
    return result


def check_version_consistency(target: Path, output: Path | None = None) -> dict:
    target = Path(target)
    output = Path(output) if output else None
    errors: list[str] = []
    warnings: list[str] = []

    pyproject_path = target / "pyproject.toml"
    init_path = target / "src" / "heitang_governance" / "__init__.py"
    skill_pack_path = target / "SKILL_PACK.json"
    manifest_path = target / "dist" / "RELEASE_ARTIFACT_MANIFEST.json"
    required_docs = [
        target / "CHANGELOG.md",
        target / "README.md",
        target / "README.zh-CN.md",
        target / "docs" / "VERSION_PLAN.md",
    ]

    required = [pyproject_path, init_path, skill_pack_path, *required_docs]
    missing = [str(path.relative_to(target)) for path in required if not path.exists()]
    if missing:
        errors.extend(f"missing version surface: {name}" for name in missing)

    package_version = None
    init_version = None
    skill_pack: dict = {}
    manifest: dict = {}
    if pyproject_path.exists():
        package_version = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))["project"]["version"]
    if init_path.exists():
        for line in init_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("__version__"):
                init_version = line.split("=", 1)[1].strip().strip("\"'")
                break
    if skill_pack_path.exists():
        skill_pack = read_json(skill_pack_path)
    if manifest_path.exists():
        manifest = read_json(manifest_path)
    else:
        warnings.append("release artifact manifest is not built yet")

    if package_version and init_version and package_version != init_version:
        errors.append("pyproject and package __version__ mismatch")
    if skill_pack:
        if skill_pack.get("stage") not in {"downloadable_executable_alpha", "local_rc_hardening_alpha", "cli_first_multi_adapter_governance_pack_alpha", "six_skill_preventive_core_alpha", "project_level_governance_hardening_candidate", "commercial_stable_release"}:
            errors.append("SKILL_PACK stage is invalid for supported release stages")
        if skill_pack.get("stage") == "commercial_stable_release":
            for key in ["stable", "release_ready", "github_ready"]:
                if skill_pack.get(key) is not True:
                    errors.append(f"SKILL_PACK {key} must be true for commercial stable release")
            if skill_pack.get("pypi_ready") is not False:
                errors.append("SKILL_PACK pypi_ready must remain false")
        else:
            for key in ["stable", "release_ready", "github_ready", "pypi_ready"]:
                if skill_pack.get(key) is not False:
                    errors.append(f"SKILL_PACK {key} must be false")
        if skill_pack.get("project_01_touch_policy") != "forbidden":
            errors.append("Project_01 touch policy must be forbidden")

    if manifest:
        if manifest.get("package_version") and package_version and manifest["package_version"] != package_version:
            errors.append("release artifact manifest package version mismatch")
        if manifest.get("stage") not in {"downloadable_executable_alpha", "local_rc_hardening_alpha", "cli_first_multi_adapter_governance_pack_alpha", "six_skill_preventive_core_alpha", "project_level_governance_hardening_candidate", "commercial_stable_release"}:
            errors.append("release artifact manifest stage mismatch")

    document_text = "\n".join(path.read_text(encoding="utf-8") for path in required_docs if path.exists()).lower()
    if _has_positive_release_claim(document_text) or "project_01 audited" in document_text or "project_01 fixed" in document_text:
        errors.append("documentation contains an invalid release or Project_01 claim")
    if "v0.5" not in document_text or "v0.6" not in document_text:
        warnings.append("documented v0.5/v0.6 boundary is incomplete")

    if any("invalid release" in item for item in errors):
        status = "invalid_claim"
    elif errors:
        status = "needs_fix"
    elif warnings:
        status = "accepted_with_warnings"
    else:
        status = "passed"
    result = {
        "status": status,
        "package_version": package_version,
        "skill_pack_stage": skill_pack.get("stage"),
        "release_status": "not_released",
        "errors": errors,
        "warnings": warnings,
    }
    if output:
        write_json(output / "version_consistency_report.json", result)
        lines = ["# Version Consistency Report", "", f"Status: `{status}`", "", "## Errors"]
        lines.extend(f"- {item}" for item in errors)
        lines.extend(["", "## Warnings"])
        lines.extend(f"- {item}" for item in warnings)
        write_text(output / "version_consistency_report.md", "\n".join(lines) + "\n")
    return result
