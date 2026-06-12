from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
import tomllib
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
ZIP_NAME = "HeiTang-Codex-Governance-Skills-v0.5-alpha.zip"
EXCLUDE_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "runtime_logs", "local_cache"}
EXCLUDE_SUFFIXES = (".egg-info",)


def should_exclude(path: Path) -> bool:
    parts = set(path.relative_to(ROOT).parts)
    if parts & EXCLUDE_DIRS:
        return True
    if any(part.startswith(".tmp") for part in path.relative_to(ROOT).parts):
        return True
    if any(part.endswith(EXCLUDE_SUFFIXES) for part in path.parts):
        return True
    return False


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(args: list[str]) -> None:
    subprocess.run(args, cwd=ROOT, check=True)


def build_wheel_and_sdist() -> None:
    DIST.mkdir(exist_ok=True)
    run([sys.executable, "-m", "pip", "wheel", "--no-deps", "--wheel-dir", str(DIST), "."])
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    base = f"heitang_codex_governance_skills-{version}.tar.gz"
    sdist = DIST / base
    with tarfile.open(sdist, "w:gz") as tar:
        for path in sorted(ROOT.rglob("*")):
            if path == DIST or should_exclude(path) or path.is_dir():
                continue
            if path.is_relative_to(DIST):
                continue
            tar.add(path, arcname=f"heitang_codex_governance_skills-{version}/{path.relative_to(ROOT)}")


def build_zip() -> Path:
    zip_path = DIST / ZIP_NAME
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(ROOT.rglob("*")):
            if should_exclude(path) or path.is_dir():
                continue
            if path == zip_path:
                continue
            rel = path.relative_to(ROOT)
            archive.write(path, rel.as_posix())
    return zip_path


def write_checksums() -> list[dict]:
    rows = []
    for path in sorted(DIST.iterdir()):
        if path.is_file() and path.name != "SHA256SUMS.txt":
            rows.append({"file": path.name, "sha256": sha256(path), "size": path.stat().st_size})
    (DIST / "SHA256SUMS.txt").write_text(
        "".join(f"{row['sha256']}  {row['file']}\n" for row in rows),
        encoding="utf-8",
    )
    return rows


def write_manifest(rows: list[dict]) -> None:
    manifest = {
        "name": "HeiTang-Codex-Governance-Skills",
        "version": "0.5-alpha",
        "package_version": "0.5.0a0",
        "stage": "cli_first_multi_adapter_governance_pack_alpha",
        "artifacts": rows,
        "offline_capable": True,
        "network_required": False,
        "stable": False,
        "release_ready": False,
        "github_ready": False,
        "pypi_ready": False,
        "project_01_touch_policy": "forbidden",
    }
    (DIST / "RELEASE_ARTIFACT_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    lines = ["# Release Artifact Manifest", "", "Stage: `cli_first_multi_adapter_governance_pack_alpha`", "", "## Artifacts"]
    lines.extend(f"- `{row['file']}` `{row['sha256']}`" for row in rows)
    (DIST / "RELEASE_ARTIFACT_MANIFEST.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    build_wheel_and_sdist()
    run([sys.executable, str(ROOT / "scripts" / "build_skill_exports.py")])
    build_zip()
    rows = write_checksums()
    write_manifest(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
