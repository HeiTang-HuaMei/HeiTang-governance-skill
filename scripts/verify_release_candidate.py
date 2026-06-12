from __future__ import annotations

import json
import zipfile

from final_gate_common import ROOT, write_report


DIST = ROOT / "dist"


def main() -> int:
    zip_path = DIST / "HeiTang-Governance-Skills-v1.0.0.zip"
    manifest = json.loads((DIST / "RELEASE_ARTIFACT_MANIFEST.json").read_text(encoding="utf-8")) if (DIST / "RELEASE_ARTIFACT_MANIFEST.json").exists() else {}
    names = zipfile.ZipFile(zip_path).namelist() if zip_path.exists() else []
    checks = {
        "zip_exists": zip_path.exists(),
        "wheel_exists": bool(list(DIST.glob("heitang_governance_skills-1.0.0-*.whl"))),
        "sdist_exists": (DIST / "heitang_governance_skills-1.0.0.tar.gz").exists(),
        "sha256sums_exists": (DIST / "SHA256SUMS.txt").exists(),
        "manifest_stage_stable": manifest.get("stage") == "commercial_stable_release",
        "codex_export_exists": any(name.startswith("dist/skills/codex/") for name in names),
        "claude_export_exists": any(name.startswith("dist/skills/claude-code/") for name in names),
        "six_skill_runtime_exists": "src/heitang_governance/guards/runtime_gates.py" in names,
        "forbidden_files_absent": not any(token in name for name in names for token in [".git/", "__pycache__/", ".pytest_cache/", "Project_01"]),
    }
    return write_report("release_candidate_report", checks)


if __name__ == "__main__":
    raise SystemExit(main())
