from __future__ import annotations


PLATFORMS = {
    "codex": {"instruction_file": "AGENTS.md", "display_name": "Codex"},
    "claude-code": {"instruction_file": "CLAUDE.md", "display_name": "Claude Code"},
}


def get_platform(platform: str) -> dict:
    if platform not in PLATFORMS:
        raise ValueError(f"unsupported platform: {platform}")
    return {"platform": platform, **PLATFORMS[platform]}
