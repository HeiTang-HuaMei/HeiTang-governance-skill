from __future__ import annotations

import hashlib
import time
from pathlib import Path


def new_session_id(target: Path, task_file: Path) -> str:
    raw = f"{Path(target).resolve()}:{Path(task_file).resolve()}:{int(time.time())}"
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:12]
