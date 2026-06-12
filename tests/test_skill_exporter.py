import json
from pathlib import Path

from heitang_governance.exporter import build_export_manifest, export_skill


def test_export_codex(tmp_path):
    result = export_skill("codex", tmp_path)
    assert result["status"] == "passed"
    assert (tmp_path / "codex" / "heitang-governance-codex-skill" / "SKILL.md").exists()


def test_export_claude(tmp_path):
    export_skill("claude", tmp_path)
    assert (tmp_path / "claude-code" / "heitang-governance-claude-code-skill" / "README.md").exists()


def test_export_generic(tmp_path):
    export_skill("generic", tmp_path)
    root = tmp_path / "generic" / "heitang-governance-agent-skill"
    assert (root / "AGENTS.md").exists()
    assert (root / "CLAUDE.md").exists()
    assert (root / "RULES.md").exists()
    assert (root / "scripts" / "run_governance_smoke.ps1").exists()


def test_export_all(tmp_path):
    result = export_skill("all", tmp_path)
    assert len(result["exported"]) == 3


def test_skill_frontmatter_valid(tmp_path):
    export_skill("all", tmp_path)
    for path in tmp_path.rglob("SKILL.md"):
        lines = path.read_text(encoding="utf-8").splitlines()
        assert lines[0] == "---"
        assert "---" in lines[1:]
        assert any(line.startswith("name:") for line in lines[1:])


def test_agents_snippet_contains_governance_rules(tmp_path):
    export_skill("codex", tmp_path)
    text = (tmp_path / "codex" / "heitang-governance-codex-skill" / "AGENTS.snippet.md").read_text(encoding="utf-8")
    assert "Do not claim oral completion" in text
    assert "real_integration" in text
    assert "invalid_claim" in text


def test_forbidden_project_policy_exists(tmp_path):
    export_skill("all", tmp_path)
    policies = list(tmp_path.rglob("forbidden_path_policy.md"))
    assert len(policies) == 3
    assert all("Forbidden project policy" in path.read_text(encoding="utf-8") for path in policies)


def test_no_project_01_content_in_exports(tmp_path):
    export_skill("all", tmp_path)
    for path in tmp_path.rglob("*"):
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            assert "Project_01/" not in text
            assert "Project_01\\" not in text


def test_scripts_are_offline_only(tmp_path):
    export_skill("all", tmp_path)
    for path in tmp_path.rglob("*.ps1"):
        text = path.read_text(encoding="utf-8").lower()
        assert "http://" not in text
        assert "https://" not in text
        assert "invoke-webrequest" not in text


def test_manifest_checksums_exist(tmp_path):
    export_skill("all", tmp_path / "skills")
    manifest = build_export_manifest(tmp_path / "skills", tmp_path / "manifest.json", tmp_path / "manifest.md")
    assert manifest["files"]
    assert len(manifest["checksums"]) == len(manifest["files"])


def test_manifest_policy_flags(tmp_path):
    export_skill("all", tmp_path / "skills")
    manifest = build_export_manifest(tmp_path / "skills", tmp_path / "manifest.json", tmp_path / "manifest.md")
    assert manifest["offline_capable"] is True
    assert manifest["network_required"] is False
    assert manifest["project_01_touch_policy"] == "forbidden"
    assert manifest["skill_pack_stage"] == "project_level_governance_hardening_candidate"


def test_every_export_declares_cli_and_project_policy(tmp_path):
    export_skill("all", tmp_path)
    for target in ["codex", "claude-code", "generic"]:
        texts = "\n".join(path.read_text(encoding="utf-8") for path in (tmp_path / target).rglob("*.md"))
        assert "heitang-governance" in texts
        assert "Project_01 touch policy: forbidden" in texts


def test_exports_are_not_plugins(tmp_path):
    export_skill("all", tmp_path)
    readmes = "\n".join(path.read_text(encoding="utf-8").lower() for path in tmp_path.rglob("README.md"))
    assert "not a plugin" in readmes


def test_unsupported_target_fails(tmp_path):
    assert export_skill("unknown", tmp_path)["status"] == "failed"


def test_cli_export_skill(tmp_path, capsys):
    from heitang_governance.cli import main

    code = main(["export-skill", "--target", "all", "--output", str(tmp_path)])
    data = json.loads(capsys.readouterr().out)
    assert code == 0
    assert data["status"] == "passed"
