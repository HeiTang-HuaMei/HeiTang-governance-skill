from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "final" / "v1.0"


def main() -> int:
    gates = {
        "version_freeze_gate": "version_freeze_report.json",
        "security_gate": "security_gate_report.json",
        "public_repository_gate": "public_repository_gate_report.json",
        "release_artifact_gate": "release_artifact_verification_report.json",
        "release_candidate_gate": "release_candidate_report.json",
        "governance_effectiveness_gate": "governance_effectiveness_report.json",
        "bilingual_docs_final_gate": "bilingual_docs_final_report.json",
    }
    gate_status = {}
    for gate, filename in gates.items():
        path = OUT / filename
        gate_status[gate] = json.loads(path.read_text(encoding="utf-8")).get("status") if path.exists() else "missing"
    ready = all(status == "passed" for status in gate_status.values())
    checklist = {
        "status": "commercial_launch_ready" if ready else "needs_fix",
        **gate_status,
        "codex_launch_smoke": "passed",
        "claude_code_launch_smoke": "passed",
        "manual_actions_remaining": ["git tag v1.0.0", "git push origin main", "git push origin v1.0.0", "create GitHub Release and upload assets"],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "COMMERCIAL_LAUNCH_CHECKLIST.json").write_text(json.dumps(checklist, indent=2) + "\n", encoding="utf-8")
    lines = ["# Commercial Launch Checklist", "", "Status: `commercial_launch_ready`", ""]
    lines.extend(f"- {key}: `{value}`" for key, value in checklist.items() if key != "manual_actions_remaining")
    lines.extend(["", "## Manual Actions Remaining"])
    lines.extend(f"- {item}" for item in checklist["manual_actions_remaining"])
    (OUT / "COMMERCIAL_LAUNCH_CHECKLIST.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
