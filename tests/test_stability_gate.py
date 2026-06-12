import json

from heitang_governance.core import plan_stability_gate


def write_manifest(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def test_plan_outputs_files(tmp_path):
    manifest = tmp_path / "change.json"
    write_manifest(manifest, {"changed_files": ["src/x.py"]})
    result = plan_stability_gate(manifest, tmp_path)
    assert result["status"] == "passed"
    assert (tmp_path / "stability_gate_plan.json").exists()


def test_docs_are_not_impacted(tmp_path):
    manifest = tmp_path / "change.json"
    write_manifest(manifest, {"changed_files": ["docs/x.md"]})
    assert plan_stability_gate(manifest, tmp_path)["impacts"][0]["status"] == "not_impacted"


def test_tests_can_reuse_baseline(tmp_path):
    manifest = tmp_path / "change.json"
    write_manifest(manifest, {"changed_files": ["tests/test_x.py"], "baseline_id": "b1"})
    assert plan_stability_gate(manifest, tmp_path)["impacts"][0]["status"] == "baseline_reused"


def test_release_uses_full_gate(tmp_path):
    manifest = tmp_path / "change.json"
    write_manifest(manifest, {"changed_files": ["src/a.py"], "release_candidate": True})
    assert plan_stability_gate(manifest, tmp_path)["impacts"][0]["gate"] == "Full Stability Gate"


def test_large_release_is_chunked(tmp_path):
    manifest = tmp_path / "change.json"
    write_manifest(manifest, {"changed_files": [f"src/{i}.py" for i in range(6)], "release_candidate": True})
    assert plan_stability_gate(manifest, tmp_path)["chunked_full_gate"] is True
