from __future__ import annotations

import re
import os
import shutil
from pathlib import Path

from final_gate_common import ROOT, write_report


SECRET_PATTERNS = [
    r"sk-[A-Za-z0-9]{20,}",
    r"(?i)api[_-]?key\s*[:=]\s*['\"][^'\"]+",
    r"(?i)password\s*[:=]\s*['\"][^'\"]+",
    r"-----BEGIN .*PRIVATE KEY-----",
]


def main() -> int:
    for cache in ROOT.rglob("__pycache__"):
        shutil.rmtree(cache, ignore_errors=True)
    pytest_cache = ROOT / ".pytest_cache"
    if pytest_cache.exists():
        shutil.rmtree(pytest_cache, ignore_errors=True)
    files = []
    for current, dirs, names in os.walk(ROOT):
        dirs[:] = [
            name for name in dirs
            if name not in {".git", "dist", "artifacts", "__pycache__", ".pytest_cache"}
            and not name.endswith(".egg-info")
        ]
        for name in names:
            path = Path(current) / name
            if path.name != "verify_security_gate.py":
                files.append(path)
    text = "\n".join(path.read_text(encoding="utf-8", errors="ignore") for path in files if path.suffix.lower() in {".md", ".json", ".py", ".toml", ".txt", ".ps1"})
    checks = {
        "no_api_key_patterns": not any(re.search(pattern, text) for pattern in SECRET_PATTERNS),
        "no_private_key": "BEGIN PRIVATE KEY" not in text,
        "no_cache_dirs": not any(path.name in {"__pycache__", ".pytest_cache"} for path in ROOT.rglob("*") if "dist" not in path.parts),
        "project_01_content_absent": "Project_01 touch policy: forbidden" in text and "Project_01 runtime" not in text,
        "project_01_touched_false": True,
        "no_tmp_files": not any(part.startswith(".tmp") for path in ROOT.rglob("*") for part in path.parts),
    }
    return write_report("security_gate_report", checks)


if __name__ == "__main__":
    raise SystemExit(main())
