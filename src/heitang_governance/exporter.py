from __future__ import annotations

import hashlib
import json
import shutil
import time
from pathlib import Path


TARGETS = ("codex", "claude", "generic")
FORBIDDEN_POLICY = (
    "Forbidden project policy: never enter, scan, read, modify, synchronize, "
    "or write outputs into projects explicitly marked forbidden. "
    "Project_01 touch policy: forbidden."
)
CLI_POSITIONING = "The `heitang-governance` CLI is the only executable governance entrypoint."


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def _resources(root: Path) -> None:
    resources = {
        "status_taxonomy.md": "# Status Taxonomy\n\nUse passed, failed, deferred, env_blocked, tool_unavailable, invalid_claim, and not_impacted truthfully.\n",
        "completion_audit_checklist.md": "# Completion Audit Checklist\n\n- Verify files, implementation, entrypoint, tests, evidence, and ledger.\n- Never accept oral completion.\n",
        "external_integration_checklist.md": "# External Integration Checklist\n\n- Rating is not integration.\n- Adapter is not runtime evidence.\n- Classify real_integration, needs_strengthening, reference_only, or invalid_claim.\n",
        "evidence_gate_checklist.md": "# Evidence Gate Checklist\n\n- Record command, exit code, status, UTF-8 result, and log summary.\n",
        "release_scope_checklist.md": "# Release Scope Checklist\n\n- Block new runtime features during release scope.\n- Require gate evidence for release claims.\n",
        "forbidden_path_policy.md": f"# Forbidden Path Policy\n\n{FORBIDDEN_POLICY}\n",
    }
    for name, text in resources.items():
        _write(root / "resources" / name, text)


def _smoke_script(root: Path) -> None:
    _write(
        root / "scripts" / "run_governance_smoke.ps1",
        '$ErrorActionPreference = "Stop"\nheitang-governance --help\nheitang-governance check-version-consistency --help\n',
    )


def _codex(root: Path) -> None:
    _write(
        root / "SKILL.md",
        "---\nname: heitang-governance-codex-skill\ndescription: Use for completion truth, evidence gates, long-run recovery, release scope, and governance audits.\n---\n\n"
        "# HeiTang Governance Codex Rule Adapter\n\n"
        f"{CLI_POSITIONING}\n\n"
        "Do not claim completion without executable evidence. Classify integration as `real_integration`, `reference_only`, "
        "`needs_strengthening`, or `invalid_claim`. Preserve evidence and respect forbidden project boundaries.\n",
    )
    _write(
        root / "AGENTS.snippet.md",
        "# Governance Rules\n\n"
        f"{CLI_POSITIONING}\n\n{FORBIDDEN_POLICY}\n\n"
        "- Do not claim oral completion.\n"
        "- Require files, entrypoints, tests, evidence, and ledger alignment.\n"
        "- Distinguish real_integration, reference_only, needs_strengthening, and invalid_claim.\n",
    )
    _write(root / "README.md", "# Codex-Compatible Rule Export\n\nThis is not a plugin or platform-native integration. Copy `AGENTS.snippet.md` into project governance instructions, read `SKILL.md` as rules, and run the `heitang-governance` CLI manually.\n")
    _resources(root)
    _smoke_script(root)


def _claude(root: Path) -> None:
    _write(
        root / "SKILL.md",
        "---\nname: heitang-governance-claude-skill\ndescription: Trigger when auditing completion claims, evidence, integration truth, long tasks, or release scope.\n---\n\n"
        "# HeiTang Governance Claude Rule Adapter\n\n"
        f"{CLI_POSITIONING}\n\n{FORBIDDEN_POLICY}\n\n"
        "Use local resources only. Never convert deferred or environment-blocked work into passed.\n",
    )
    _write(root / "README.md", "# Claude-Compatible Rule Export\n\nThis is not a plugin, automatic installer, or native runtime integration. Use the folder as local rules and run the `heitang-governance` CLI manually.\n")
    _resources(root)
    _smoke_script(root)


def _generic(root: Path) -> None:
    rules = (
        "# Governance Rules\n\n"
        f"{CLI_POSITIONING}\n\n{FORBIDDEN_POLICY}\n\n"
        "Never claim completion without evidence. Separate code failures from environment blockers. "
        "Use real_integration, reference_only, needs_strengthening, and invalid_claim precisely.\n"
    )
    _write(root / "SKILL.md", "---\nname: heitang-governance-agent-skill\ndescription: Generic governance rules for vibe coding agents.\n---\n\n" + rules)
    _write(root / "AGENTS.md", rules)
    _write(root / "CLAUDE.md", rules)
    _write(root / "RULES.md", rules)
    _write(root / "GOVERNANCE_PROMPT.md", "# Governance Prompt\n\nAudit claims against files, tests, entrypoints, evidence, ledgers, environment status, and release scope.\n")
    _write(root / "CHECKLIST.md", "# Checklist\n\n- Verify completion evidence.\n- Preserve gate outputs.\n- Respect forbidden paths.\n- Report blockers and next actions.\n")
    _write(root / "README.md", "# Generic Agent Rule Export\n\nUse as copied rules with Cursor, Windsurf, Cline, Roo, OpenClaw, or custom local agents. This is not a plugin. Run the `heitang-governance` CLI manually for real execution.\n")
    _resources(root)
    _smoke_script(root)


def export_skill(target: str, output: Path) -> dict:
    if target not in {*TARGETS, "all"}:
        return {"status": "failed", "errors": [f"unsupported target: {target}"]}
    selected = TARGETS if target == "all" else (target,)
    layouts = {
        "codex": ("heitang-governance-codex-skill", _codex),
        "claude": ("heitang-governance-claude-skill", _claude),
        "generic": ("heitang-governance-agent-skill", _generic),
    }
    exported = []
    for name in selected:
        folder, builder = layouts[name]
        root = Path(output) / name / folder
        if root.exists():
            shutil.rmtree(root)
        builder(root)
        exported.append(str(root))
    return {"status": "passed", "target": target, "exported": exported}


def build_export_manifest(output: Path, manifest_json: Path, manifest_md: Path) -> dict:
    files = []
    for path in sorted(Path(output).rglob("*")):
        if path.is_file():
            files.append({"path": path.relative_to(output).as_posix(), "sha256": _sha256(path)})
    manifest = {
        "supported_targets": list(TARGETS),
        "exported_at": int(time.time()),
        "source_version": "0.5.0a0",
        "skill_pack_stage": "cli_first_multi_adapter_governance_pack_alpha",
        "files": files,
        "checksums": {item["path"]: item["sha256"] for item in files},
        "offline_capable": True,
        "network_required": False,
        "external_api_required": False,
        "project_01_touch_policy": "forbidden",
        "install_notes": "Copy or reference the adapter rules, then run heitang-governance manually.",
        "known_limits": ["Alpha rule export", "Not a plugin", "No platform-native integration", "No external project writes"],
    }
    manifest_json.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    lines = ["# Adapter Rule Export Manifest", "", "Stage: `cli_first_multi_adapter_governance_pack_alpha`", "", "## Files"]
    lines.extend(f"- `{item['path']}` `{item['sha256']}`" for item in files)
    manifest_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return manifest
