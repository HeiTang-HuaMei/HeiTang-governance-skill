import json

from heitang_governance.core import check_release_scope


def write_fixture(root, version=None, lock=None, change=None, roadmap=None):
    root.mkdir(parents=True, exist_ok=True)
    version = version or {"stage": "candidate", "scope_id": "s1", "release_ready": False}
    lock = lock or {"scope_id": version.get("scope_id")}
    change = change or {"changes": [{"type": "hardening", "declared_as": "hardening"}]}
    roadmap = roadmap or {"state": version.get("stage"), "open_blockers": []}
    (root / "version_plan.json").write_text(json.dumps(version), encoding="utf-8")
    (root / "release_scope_lock.json").write_text(json.dumps(lock), encoding="utf-8")
    (root / "change_manifest.json").write_text(json.dumps(change), encoding="utf-8")
    (root / "roadmap_state.json").write_text(json.dumps(roadmap), encoding="utf-8")


def test_valid_hardening_passes(tmp_path):
    write_fixture(tmp_path)
    assert check_release_scope(tmp_path)["status"] == "passed"


def test_new_feature_during_release_invalid_scope(tmp_path):
    write_fixture(tmp_path, version={"stage": "release", "scope_id": "s1"}, change={"changes": [{"type": "new_feature"}]})
    assert check_release_scope(tmp_path)["status"] == "invalid_scope"


def test_stable_candidate_mismatch_needs_fix(tmp_path):
    write_fixture(tmp_path, version={"stage": "stable", "scope_id": "s1"}, roadmap={"state": "candidate", "open_blockers": []})
    assert check_release_scope(tmp_path)["status"] == "needs_fix"


def test_release_ready_without_evidence_invalid_claim(tmp_path):
    write_fixture(tmp_path, version={"stage": "candidate", "scope_id": "s1", "release_ready": True, "gate_evidence": False})
    assert check_release_scope(tmp_path)["status"] == "invalid_claim"


def test_scope_lock_mismatch_needs_fix(tmp_path):
    write_fixture(tmp_path, version={"stage": "candidate", "scope_id": "s1"}, lock={"scope_id": "s2"})
    assert check_release_scope(tmp_path)["status"] == "needs_fix"


def test_warning_only_case(tmp_path):
    write_fixture(tmp_path, change={"changes": [{"type": "hardening", "declared_as": "new_feature"}]})
    assert check_release_scope(tmp_path)["status"] == "accepted_with_warnings"


def test_open_blocker_needs_fix(tmp_path):
    write_fixture(tmp_path, version={"stage": "candidate", "scope_id": "s1", "release_ready": True, "gate_evidence": True}, roadmap={"state": "candidate", "open_blockers": ["gate"]})
    assert check_release_scope(tmp_path)["status"] == "needs_fix"


def test_outputs_files(tmp_path):
    write_fixture(tmp_path / "target")
    result = check_release_scope(tmp_path / "target", tmp_path / "out")
    assert result["status"] == "passed"
    assert (tmp_path / "out" / "release_scope_report.json").exists()
    assert (tmp_path / "out" / "release_scope_report.md").exists()


def test_sanitized_release_scope_fixture():
    assert check_release_scope("examples/dogfood_project_01_style_release_scope")["status"] == "passed"
