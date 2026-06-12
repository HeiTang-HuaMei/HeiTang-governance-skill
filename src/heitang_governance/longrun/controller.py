from __future__ import annotations

import json
from pathlib import Path

from ..guards.task_lifecycle import prepare_task
from .approval_policy import approval_policy
from .codex_adapter import continuation_context as codex_context
from .claude_code_adapter import continuation_context as claude_context
from .retry_policy import retry_policy
from .session import new_session_id


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _root(target: Path) -> Path:
    return Path(target) / ".heitang-governance" / "longrun" / "sessions"


def start(target: Path, platform: str, task_file: Path, profile: str) -> dict:
    session_id = new_session_id(target, task_file)
    root = _root(target) / session_id
    session = {"session_id": session_id, "target": str(target), "platform": platform, "task_file": str(task_file), "profile": profile, "status": "running"}
    prepare_task(profile, task_file, root)
    _write_json(root / "session.json", session)
    _write_json(root / "checkpoint.json", {"session_id": session_id, "stage": "started", "next_action": "continue from task_guard"})
    (root / "next_action.md").write_text("# Next Action\n\nContinue from task_guard.\n", encoding="utf-8")
    (root / "resume_protocol.md").write_text("# Resume Protocol\n\nDo not reinterpret the goal. Read session, checkpoint, scope lock, and next_action.\n", encoding="utf-8")
    (root / "attempt_log.jsonl").write_text(json.dumps({"event": "started", "status": "running"}) + "\n", encoding="utf-8")
    (root / "approval_queue.jsonl").write_text("", encoding="utf-8")
    _write_json(root / "runtime_status.json", {"status": "running", "retry_policy": retry_policy(), "approval_policy": approval_policy()})
    return {"status": "passed", "session_id": session_id, "session_dir": str(root)}


def status(session: Path) -> dict:
    root = Path(session)
    data = json.loads((root / "runtime_status.json").read_text(encoding="utf-8"))
    return {"status": "passed", "session_dir": str(root), "runtime_status": data}


def resume(session: Path) -> dict:
    root = Path(session)
    session_data = json.loads((root / "session.json").read_text(encoding="utf-8"))
    context = codex_context(session_data) if session_data["platform"] == "codex" else claude_context(session_data)
    _write_json(root / "runtime_status.json", {"status": "resumed", "retry_policy": retry_policy(), "approval_policy": approval_policy()})
    return {"status": "passed", "session_dir": str(root), "continuation_context": context}


def approve(session: Path, request: str) -> dict:
    policy = approval_policy()
    allowed = request not in policy["high_risk_actions_never_auto_approve"]
    return {"status": "passed" if allowed else "blocked", "request": request, "auto_approve_requests": False}


def config(target: Path) -> dict:
    return {"status": "passed", "target": str(target), "retry_policy": retry_policy(), "approval_policy": approval_policy()}
