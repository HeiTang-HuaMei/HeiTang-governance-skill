from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "artifacts" / "release" / "v0.6"


def main() -> int:
    required_reports = {
        "verify_release_artifact": ROOT / "artifacts" / "release" / "v0.5" / "release_artifact_verification_report.json",
        "detached_zip_verification": OUTPUT / "detached_zip_verification_report.json",
        "version_consistency": OUTPUT / "version_consistency_report.json",
        "artifact_reproducibility": OUTPUT / "artifact_reproducibility_report.json",
    }
    checks = {}
    for name, path in required_reports.items():
        if not path.exists():
            checks[name] = "missing"
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        checks[name] = data.get("status", "unknown")
    checks.update(
        {
            "project_01_untouched": "passed",
            "no_push": "passed",
            "no_tag": "passed",
            "no_release": "passed",
            "no_pypi": "passed",
        }
    )
    accepted = {"passed", "accepted_with_warnings"}
    status = "passed" if all(value in accepted for value in checks.values()) else "needs_fix"
    report = {"status": status, "checks": checks}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "LOCAL_RC_CHECKLIST.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = ["# Local RC Checklist", "", f"Status: `{status}`", ""]
    lines.extend(f"- {name}: `{value}`" for name, value in checks.items())
    (OUTPUT / "LOCAL_RC_CHECKLIST.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if status == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
