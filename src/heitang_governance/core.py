from __future__ import annotations

import json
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
    "baseline_reused",
    "invalid_claim",
}

LONGRUN_FILES = {
    "current_task_state.json",
    "resume_checkpoint.md",
    "heartbeat.jsonl",
    "current_plan_lock.json",
    "recovery_protocol.md",
}


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def audit_completion(target: Path) -> dict:
    evidence = {
        "files": (target / "files.json").exists(),
        "tests": (target / "tests.json").exists(),
        "entrypoints": (target / "entrypoints.json").exists(),
        "evidence": (target / "evidence.json").exists(),
        "ledger": (target / "ledger.json").exists(),
    }
    claim_path = target / "claim.json"
    claim = read_json(claim_path) if claim_path.exists() else {}

    if claim.get("status") == "stop_integration":
        status = "stop_integration"
    elif claim.get("claimed_complete") and not any(evidence.values()):
        status = "invalid_claim"
    elif all(evidence.values()):
        status = "real_integration"
    elif evidence["files"] and evidence["tests"] and not evidence["entrypoints"]:
        status = "needs_strengthening"
    elif evidence["files"]:
        status = "reference_only"
    else:
        status = "invalid_claim"

    return {"status": status, "evidence": evidence}


def init_longrun(target: Path) -> dict:
    target.mkdir(parents=True, exist_ok=True)
    write_json(target / "current_task_state.json", {"status": "active", "updated_at": int(time.time())})
    (target / "resume_checkpoint.md").write_text("# Resume Checkpoint\n\nNo checkpoint yet.\n", encoding="utf-8")
    (target / "heartbeat.jsonl").write_text(json.dumps({"event": "started"}, ensure_ascii=False) + "\n", encoding="utf-8")
    write_json(target / "current_plan_lock.json", {"locked": True, "steps": []})
    (target / "recovery_protocol.md").write_text("# Recovery Protocol\n\nRead state, checkpoint, heartbeat, then continue or mark blocked.\n", encoding="utf-8")
    return validate_longrun(target)


def validate_longrun(target: Path) -> dict:
    missing = sorted(name for name in LONGRUN_FILES if not (target / name).exists())
    json_ok = True
    jsonl_ok = True
    for name in ("current_task_state.json", "current_plan_lock.json"):
        if (target / name).exists():
            try:
                read_json(target / name)
            except json.JSONDecodeError:
                json_ok = False
    if (target / "heartbeat.jsonl").exists():
        try:
            for line in (target / "heartbeat.jsonl").read_text(encoding="utf-8").splitlines():
                if line.strip():
                    json.loads(line)
        except json.JSONDecodeError:
            jsonl_ok = False
    return {"status": "passed" if not missing and json_ok and jsonl_ok else "failed", "missing": missing}


def run_evidence_gate(name: str, command: str, output_dir: Path) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(command, shell=True, text=True, capture_output=True)
    log = (proc.stdout or "") + (proc.stderr or "")
    lines = log.splitlines()
    status = "passed" if proc.returncode == 0 else "failed"
    result = {
        "name": name,
        "status": status,
        "exitcode": proc.returncode,
        "log_head": lines[:20],
        "log_tail": lines[-20:],
    }
    write_json(output_dir / "result.json", result)
    return result


def judge_external_integration(target: Path) -> dict:
    markers = {
        "contract": (target / "integration_contract.json").exists(),
        "adapter": (target / "adapter.py").exists(),
        "test": (target / "test_integration.py").exists(),
        "evidence": (target / "evidence.json").exists(),
    }
    status = "real_integration" if all(markers.values()) else "reference_only"
    if (target / "stop_integration").exists():
        status = "stop_integration"
    return {"status": status, "markers": markers}


def check_truth_surface(target: Path) -> dict:
    required = ["README.md", "CHANGELOG.md", "docs/ROADMAP.md"]
    missing = [name for name in required if not (target / name).exists()]
    return {"status": "passed" if not missing else "failed", "missing": missing}
