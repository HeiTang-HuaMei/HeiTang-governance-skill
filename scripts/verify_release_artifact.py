from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import venv
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
ARTIFACTS = ROOT / "artifacts" / "final" / "v1.0"
ZIP_NAME = "HeiTang-Governance-Skills-v1.0.0.zip"
FORBIDDEN = [".git/", "__pycache__/", ".pytest_cache/", ".egg-info/", ".tmp", "runtime_logs/", "local_cache/", "Project_01"]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(args: list[str], cwd: Path) -> None:
    subprocess.run(args, cwd=cwd, check=True)


def verify_checksums() -> None:
    checksums = DIST / "SHA256SUMS.txt"
    if not checksums.exists():
        raise AssertionError("SHA256SUMS.txt missing")
    for line in checksums.read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        if sha256(DIST / name) != expected:
            raise AssertionError(f"checksum mismatch: {name}")


def verify_zip(zip_path: Path) -> None:
    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
        for name in names:
            if any(token in name for token in FORBIDDEN):
                raise AssertionError(f"forbidden zip member: {name}")
        required = ["README.md", "README.en.md", "START_HERE.md", "START_HERE.en.md", "CHANGELOG.md", "CHANGELOG.en.md", "LICENSE", "pyproject.toml", "src/", "skills/", "rule_packs/", "schemas/", "docs/", "pitfalls/", "examples/", "tests/", "install/", "dist/skills/codex/", "dist/skills/claude-code/", "SKILL_PACK.json", "SKILL_PACK.md"]
        for item in required:
            if item.endswith("/"):
                if not any(name.startswith(item) for name in names):
                    raise AssertionError(f"missing zip directory: {item}")
            elif item not in names:
                raise AssertionError(f"missing zip file: {item}")


def verify_install(wheel: Path) -> None:
    temp = ARTIFACTS / "_verify_tmp"
    if temp.exists():
        shutil.rmtree(temp)
    temp.mkdir(parents=True)
    venv_dir = temp / ".venv"
    venv.EnvBuilder(with_pip=True).create(venv_dir)
    python = venv_dir / "Scripts" / "python.exe"
    cli = venv_dir / "Scripts" / "heitang-governance.exe"
    run([str(python), "-m", "pip", "install", "--no-index", str(wheel)], temp)
    for args in [
        [str(cli), "--help"],
        [str(cli), "validate-report", "--help"],
        [str(cli), "build-audit-ledger", "--help"],
        [str(cli), "classify-env-dependency", "--help"],
        [str(cli), "check-release-scope", "--help"],
        [str(cli), "check-workspace-memory-lock", "--help"],
        [str(cli), "check-core-ui-contract", "--help"],
        [str(cli), "check-version-consistency", "--help"],
        [str(cli), "export-skill", "--help"],
        [str(cli), "prepare-task", "--help"],
        [str(cli), "checkpoint-task", "--help"],
        [str(cli), "before-complete", "--help"],
        [str(cli), "run-guard-profile", "--help"],
        [str(cli), "run-skill", "--help"],
        [str(cli), "start-longrun", "--help"],
        [str(cli), "resume-longrun", "--help"],
        [str(cli), "longrun-status", "--help"],
        [str(cli), "longrun-approve", "--help"],
        [str(cli), "verify-project-governance", "--help"],
        [str(cli), "classify-env-dependency", "--target", str(ROOT / "examples" / "dogfood_project_01_style_env_blocked")],
    ]:
        run(args, ROOT)
    shutil.rmtree(temp)


def main() -> int:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    zip_path = DIST / ZIP_NAME
    wheels = sorted(DIST.glob("heitang_governance_skills-*.whl"))
    sdists = sorted(DIST.glob("heitang_governance_skills-*.tar.gz"))
    if not zip_path.exists() or not wheels or not sdists:
        raise AssertionError("release artifacts missing")
    verify_checksums()
    verify_zip(zip_path)
    verify_install(wheels[0])
    report = {
        "status": "passed",
        "zip": str(zip_path),
        "wheel": str(wheels[0]),
        "sdist": str(sdists[0]),
        "cli_smoke": "passed",
        "sanitized_example": "passed",
    }
    (ARTIFACTS / "release_artifact_verification_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (ARTIFACTS / "release_artifact_verification_report.md").write_text("# Release Artifact Verification\n\nStatus: `passed`\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
