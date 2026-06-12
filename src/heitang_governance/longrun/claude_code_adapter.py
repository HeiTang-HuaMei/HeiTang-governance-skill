def continuation_context(session: dict) -> str:
    return f"Claude Code continuation for {session['session_id']}: read checkpoint and next_action before continuing."
