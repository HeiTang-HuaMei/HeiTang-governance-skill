from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dist" / "skills"
REPORT_DIR = ROOT / "artifacts" / "skill_exports" / "v0.7"
TARGETS = {
    "codex": "heitang-governance-codex-skill",
    "claude-code": "heitang-governance-claude-code-skill",
    "generic": "heitang-governance-agent-skill",
}
NETWORK_MARKERS = ["invoke-webrequest", "curl ", "wget ", "http://", "https://"]
REQUIRED_MARKERS = [
    "heitang-governance",
    "project_01 touch policy: forbidden",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def valid_frontmatter(path: Path) -> bool:
    lines = path.read_text(encoding="utf-8").splitlines()
    return len(lines) >= 4 and lines[0] == "---" and "---" in lines[1:] and any(line.startswith("name:") for line in lines[1:])


def main() -> int:
    errors = []
    manifest_path = ROOT / "SKILL_EXPORT_MANIFEST.json"
    if not manifest_path.exists():
        errors.append("SKILL_EXPORT_MANIFEST.json missing")
        manifest = {}
    else:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    for target, folder in TARGETS.items():
        root = OUTPUT / target / folder
        for name in ["SKILL.md", "README.md", "resources", "scripts"]:
            if not (root / name).exists():
                errors.append(f"{target}: missing {name}")
        if (root / "SKILL.md").exists() and not valid_frontmatter(root / "SKILL.md"):
            errors.append(f"{target}: invalid SKILL.md frontmatter")
        combined = ""
        for path in root.rglob("*") if root.exists() else []:
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8").lower()
            combined += "\n" + text
            if path.suffix.lower() == ".ps1" and any(marker in text for marker in NETWORK_MARKERS):
                errors.append(f"{target}: network access found in {path.name}")
        for marker in REQUIRED_MARKERS:
            if marker not in combined:
                errors.append(f"{target}: required marker missing: {marker}")
        if "project_01/" in combined or "project_01\\" in combined:
            errors.append(f"{target}: Project_01 path content found")

    for item in manifest.get("files", []):
        path = OUTPUT / item["path"]
        if not path.exists() or sha256(path) != item["sha256"]:
            errors.append(f"checksum mismatch: {item['path']}")

    status = "passed" if not errors else "failed"
    report = {
        "status": status,
        "targets": list(TARGETS),
        "frontmatter": "passed" if not any("frontmatter" in item for item in errors) else "failed",
        "offline_scripts": "passed" if not any("network access" in item for item in errors) else "failed",
        "project_01_files": "absent" if not any("Project_01 path" in item for item in errors) else "found",
        "errors": errors,
    }
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "skill_export_verification_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (REPORT_DIR / "skill_export_verification_report.md").write_text(f"# Skill Export Verification\n\nStatus: `{status}`\n", encoding="utf-8")
    return 0 if status == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
