from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import venv
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ZIP_PATH = ROOT / "dist" / "HeiTang-Codex-Governance-Skills-v0.5-alpha.zip"
OUTPUT = ROOT / "artifacts" / "release" / "v0.6"
FORBIDDEN = [".git/", "__pycache__/", ".pytest_cache/", ".egg-info/", ".tmp", "runtime_logs/", "local_cache/", "Project_01"]


def run(args: list[str], cwd: Path) -> None:
    subprocess.run(args, cwd=cwd, check=True)


def main() -> int:
    if not ZIP_PATH.exists():
        raise AssertionError(f"zip not found: {ZIP_PATH}")
    with zipfile.ZipFile(ZIP_PATH) as archive:
        names = archive.namelist()
        bad = [name for name in names if any(token in name for token in FORBIDDEN)]
        if bad:
            raise AssertionError(f"forbidden zip members: {bad}")

        with tempfile.TemporaryDirectory(prefix="heitang-detached-") as temp_name:
            detached = Path(temp_name)
            archive.extractall(detached)
            wheels = sorted((detached / "dist").glob("heitang_codex_governance_skills-*.whl"))
            if not wheels:
                raise AssertionError("detached wheel missing")
            venv_dir = detached / ".venv"
            venv.EnvBuilder(with_pip=True).create(venv_dir)
            python = venv_dir / "Scripts" / "python.exe"
            cli = venv_dir / "Scripts" / "heitang-governance.exe"
            run([str(python), "-m", "pip", "install", "--no-index", str(wheels[0])], detached)
            for args in [
                [str(cli), "--help"],
                [str(cli), "check-version-consistency", "--help"],
                [str(cli), "export-skill", "--help"],
                [str(cli), "classify-env-dependency", "--target", str(detached / "examples" / "dogfood_project_01_style_env_blocked")],
            ]:
                run(args, detached)

    OUTPUT.mkdir(parents=True, exist_ok=True)
    report = {
        "status": "passed",
        "zip": str(ZIP_PATH),
        "detached_source_independent": True,
        "offline_install": "passed",
        "cli_smoke": "passed",
        "sanitized_example": "passed",
        "project_01_touched": False,
    }
    (OUTPUT / "detached_zip_verification_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (OUTPUT / "detached_zip_verification_report.md").write_text("# Detached Zip Verification\n\nStatus: `passed`\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
