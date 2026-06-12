from heitang_governance.longrun.claude_code_adapter import continuation_context as claude_context
from heitang_governance.longrun.codex_adapter import continuation_context as codex_context


def test_longrun_adapters_generate_context():
    session = {"session_id": "abc"}
    assert "Codex continuation" in codex_context(session)
    assert "Claude Code continuation" in claude_context(session)
