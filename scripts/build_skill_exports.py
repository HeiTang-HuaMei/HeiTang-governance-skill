from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from heitang_governance.exporter import build_export_manifest, export_skill


OUTPUT = ROOT / "dist" / "skills"


def main() -> int:
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir(parents=True)
    result = export_skill("all", OUTPUT)
    if result["status"] != "passed":
        return 1
    build_export_manifest(
        OUTPUT,
        ROOT / "SKILL_EXPORT_MANIFEST.json",
        ROOT / "SKILL_EXPORT_MANIFEST.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
