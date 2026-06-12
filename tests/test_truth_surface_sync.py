from pathlib import Path

from heitang_governance.core import check_truth_surface


def make_truth_root(root: Path, readme="v0.2 dogfood-ready alpha", readme_zh="v0.2 dogfood-ready alpha", extra=""):
    (root / "docs").mkdir()
    (root / "README.md").write_text(readme + extra, encoding="utf-8")
    (root / "README.zh-CN.md").write_text(readme_zh, encoding="utf-8")
    (root / "CHANGELOG.md").write_text("0.2.0", encoding="utf-8")
    (root / "docs" / "ROADMAP.md").write_text("v0.2", encoding="utf-8")
    (root / "docs" / "LEDGER.md").write_text("v0.2", encoding="utf-8")


def test_current_repo_truth_surface_passes(tmp_path):
    result = check_truth_surface(Path("."), tmp_path)
    assert result["status"] == "passed"
    assert (tmp_path / "truth_surface_report.json").exists()


def test_missing_file_fails(tmp_path):
    make_truth_root(tmp_path)
    (tmp_path / "CHANGELOG.md").unlink()
    assert check_truth_surface(tmp_path)["status"] == "failed"


def test_release_ready_language_fails(tmp_path):
    make_truth_root(tmp_path, extra=" release ready")
    assert check_truth_surface(tmp_path)["status"] == "failed"


def test_readme_locale_status_mismatch_fails(tmp_path):
    make_truth_root(tmp_path, readme_zh="v0.2 alpha")
    assert check_truth_surface(tmp_path)["status"] == "failed"


def test_old_version_without_v02_fails(tmp_path):
    make_truth_root(tmp_path, readme="0.1.0", readme_zh="0.1.0")
    assert check_truth_surface(tmp_path)["status"] == "failed"


def test_skipped_passed_fails(tmp_path):
    make_truth_root(tmp_path, extra=" skipped passed")
    assert check_truth_surface(tmp_path)["status"] == "failed"
