def continuation_context(session: dict) -> str:
    return f"Codex continuation for {session['session_id']}: read checkpoint and next_action before continuing."
