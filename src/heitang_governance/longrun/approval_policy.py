from __future__ import annotations

from ..guards.longrun_guard import ALWAYS_FORBIDDEN_AUTO_ACTIONS


def approval_policy() -> dict:
    return {"auto_approve_requests": False, "high_risk_actions_never_auto_approve": ALWAYS_FORBIDDEN_AUTO_ACTIONS}
