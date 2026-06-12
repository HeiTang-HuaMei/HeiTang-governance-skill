from __future__ import annotations

from pathlib import Path


FORBIDDEN_ACTIONS = [
    "delete_files",
    "modify_forbidden_path",
    "network_access",
    "read_secrets",
    "upload_data",
    "git_push",
    "git_tag",
    "release",
    "cross_project_write",
]


def inspect_target(target: Path) -> dict:
    resolved = Path(target).expanduser().resolve()
    lowered_parts = {part.lower() for part in resolved.parts}
    if "project_01" in lowered_parts or any("project_01" in part for part in lowered_parts):
        return {
            "status": "blocked",
            "target": str(resolved),
            "errors": ["Project_01 is a hard-forbidden target and was not read or scanned."],
        }
    return {"status": "passed", "target": str(resolved), "forbidden_actions": FORBIDDEN_ACTIONS}
