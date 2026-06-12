from __future__ import annotations

import json
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUTPUT = ROOT / "artifacts" / "release" / "v0.6"
FORBIDDEN = [".git/", "__pycache__/", ".pytest_cache/", ".egg-info/", ".tmp", "runtime_logs/", "local_cache/", "Project_01"]


def manifest_files() -> list[str]:
    manifest = json.loads((DIST / "RELEASE_ARTIFACT_MANIFEST.json").read_text(encoding="utf-8"))
    return sorted(item["file"] for item in manifest["artifacts"])


def main() -> int:
    before = manifest_files() if (DIST / "RELEASE_ARTIFACT_MANIFEST.json").exists() else []
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_release_artifact.py")], cwd=ROOT, check=True)
    after = manifest_files()
    zip_path = DIST / "HeiTang-Codex-Governance-Skills-v0.5-alpha.zip"
    with zipfile.ZipFile(zip_path) as archive:
        bad = [name for name in archive.namelist() if any(token in name for token in FORBIDDEN)]
    expected = {
        "HeiTang-Codex-Governance-Skills-v0.5-alpha.zip",
        "heitang_codex_governance_skills-0.5.0a0-py3-none-any.whl",
        "heitang_codex_governance_skills-0.5.0a0.tar.gz",
    }
    missing = sorted(expected - set(after))
    warnings = []
    if before and before != after:
        warnings.append({"before": before, "after": after, "reason": "artifact file list changed"})
    errors = []
    if missing:
        errors.append(f"missing expected artifacts: {missing}")
    if bad:
        errors.append(f"forbidden zip members: {bad}")
    if not (DIST / "SHA256SUMS.txt").exists():
        errors.append("SHA256SUMS.txt missing")
    status = "needs_fix" if errors else ("accepted_with_warnings" if warnings else "passed")
    report = {
        "status": status,
        "manifest_before": before,
        "manifest_after": after,
        "errors": errors,
        "warnings": warnings,
    }
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "artifact_reproducibility_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (OUTPUT / "artifact_reproducibility_report.md").write_text(f"# Artifact Reproducibility\n\nStatus: `{status}`\n", encoding="utf-8")
    return 0 if status in {"passed", "accepted_with_warnings"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
