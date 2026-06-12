import json
from pathlib import Path

from heitang_governance.core import check_version_consistency


def make_project(root: Path):
    (root / "src" / "heitang_governance").mkdir(parents=True)
    (root / "docs").mkdir()
    (root / "dist").mkdir()
    (root / "pyproject.toml").write_text('[project]\nversion = "0.5.0a0"\n', encoding="utf-8")
    (root / "src" / "heitang_governance" / "__init__.py").write_text('__version__ = "0.5.0a0"\n', encoding="utf-8")
    skill_pack = {
        "stage": "local_rc_hardening_alpha",
        "stable": False,
        "release_ready": False,
        "github_ready": False,
        "pypi_ready": False,
        "project_01_touch_policy": "forbidden",
    }
    (root / "SKILL_PACK.json").write_text(json.dumps(skill_pack), encoding="utf-8")
    manifest = {"package_version": "0.5.0a0", "stage": "local_rc_hardening_alpha"}
    (root / "dist" / "RELEASE_ARTIFACT_MANIFEST.json").write_text(json.dumps(manifest), encoding="utf-8")
    docs = "v0.5 downloadable executable alpha. v0.6 local rc alpha. not stable, not release ready, not GitHub ready, not PyPI ready."
    (root / "CHANGELOG.md").write_text(docs, encoding="utf-8")
    (root / "README.md").write_text(docs, encoding="utf-8")
    (root / "README.zh-CN.md").write_text(docs, encoding="utf-8")
    (root / "docs" / "VERSION_PLAN.md").write_text(docs, encoding="utf-8")


def test_valid_version_alignment_passes(tmp_path):
    make_project(tmp_path)
    assert check_version_consistency(tmp_path)["status"] == "passed"


def test_pyproject_init_mismatch_fails(tmp_path):
    make_project(tmp_path)
    (tmp_path / "src" / "heitang_governance" / "__init__.py").write_text('__version__ = "0.4.0"\n', encoding="utf-8")
    assert check_version_consistency(tmp_path)["status"] == "needs_fix"


def test_skill_pack_stage_mismatch_fails(tmp_path):
    make_project(tmp_path)
    data = json.loads((tmp_path / "SKILL_PACK.json").read_text(encoding="utf-8"))
    data["stage"] = "stable"
    (tmp_path / "SKILL_PACK.json").write_text(json.dumps(data), encoding="utf-8")
    assert check_version_consistency(tmp_path)["status"] == "needs_fix"


def test_readme_claims_stable_invalid_claim(tmp_path):
    make_project(tmp_path)
    (tmp_path / "README.md").write_text("v0.5 v0.6 stable release ready", encoding="utf-8")
    assert check_version_consistency(tmp_path)["status"] == "invalid_claim"


def test_release_ready_flag_invalid(tmp_path):
    make_project(tmp_path)
    data = json.loads((tmp_path / "SKILL_PACK.json").read_text(encoding="utf-8"))
    data["release_ready"] = True
    (tmp_path / "SKILL_PACK.json").write_text(json.dumps(data), encoding="utf-8")
    assert check_version_consistency(tmp_path)["status"] == "needs_fix"


def test_warning_only_docs_mismatch(tmp_path):
    make_project(tmp_path)
    for name in ["CHANGELOG.md", "README.md", "README.zh-CN.md"]:
        (tmp_path / name).write_text("v0.6 not stable, not release ready", encoding="utf-8")
    (tmp_path / "docs" / "VERSION_PLAN.md").write_text("v0.6 not stable", encoding="utf-8")
    assert check_version_consistency(tmp_path)["status"] == "accepted_with_warnings"


def test_outputs_reports(tmp_path):
    make_project(tmp_path / "target")
    out = tmp_path / "out"
    check_version_consistency(tmp_path / "target", out)
    assert (out / "version_consistency_report.json").exists()
    assert (out / "version_consistency_report.md").exists()


def test_current_project_version_consistency():
    assert check_version_consistency(Path("."))["status"] == "passed"
