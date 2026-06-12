from __future__ import annotations

import hashlib
import json
import shutil
import time
from pathlib import Path

from .project_setup.managed_block import governance_block


TARGETS = ("codex", "claude-code", "generic")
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
    _write(root / "resources" / "six_skills" / "README.md", "# Six Skills\n\nLongRun, Scope & Plan Lock, Implementation Reality, Evidence & Test Gate, Integration Boundary, and Pitfall Memory.\n")
    _write(root / "resources" / "guard_profiles" / "full.md", "# Full Guard Profile\n\nApply all six skills before implementation.\n")
    _write(root / "resources" / "task_lifecycle" / "lifecycle.md", "# Task Lifecycle\n\nRun prepare-task, checkpoint-task, and before-complete.\n")
    _write(root / "resources" / "runtime_gates" / "README.md", "# Six-Skill Runtime Gates\n\nUse `heitang-governance run-skill` for longrun-guard, scope-plan-lock, implementation-reality, evidence-test-gate, integration-boundary, and pitfall-memory. Use `run-guard-profile --profile full` to aggregate all six gates.\n")
    _write(root / "resources" / "pitfalls" / "core.md", "# Core Pitfalls\n\nBlock oral completion, fake integration, status confusion, scope drift, context loss, and forbidden-project touch.\n")
    _write(
        root / "resources" / "project_setup" / "README.md",
        "# Project Setup\n\n"
        "Use `heitang-governance init-project` in dry-run mode first. Add `--apply` only after reviewing the plan. "
        "Verify with `heitang-governance verify-project-governance`.\n",
    )
    pitfalls = Path(__file__).resolve().parents[2] / "pitfalls"
    if pitfalls.is_dir():
        for source in pitfalls.glob("*.md"):
            _write(root / "resources" / "pitfalls" / source.name, source.read_text(encoding="utf-8"))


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
        "`needs_strengthening`, or `invalid_claim`. Preserve evidence and respect forbidden project boundaries.\n\n"
        "Before starting implementation, apply Full Guard Profile. Before claiming completion, run the `before-complete` gate. "
        "Use checkpoint protocol for long-running tasks.\n",
    )
    _write(
        root / "AGENTS.snippet.md",
        governance_block() + "\n",
    )
    _write(root / "README.md", "# Codex-Compatible Rule Export\n\nThis is not a platform extension. Copy `AGENTS.snippet.md` into project governance instructions, read `SKILL.md` as rules, and run the `heitang-governance` CLI manually. Runtime gates are available through `run-skill` and `run-guard-profile --profile full`.\n")
    _resources(root)
    _smoke_script(root)


def _claude(root: Path) -> None:
    _write(
        root / "SKILL.md",
        "---\nname: heitang-governance-claude-code-skill\ndescription: Trigger before and during coding tasks to apply the six-skill preventive lifecycle.\n---\n\n"
        "# HeiTang Governance Claude Code Rule Adapter\n\n"
        f"{CLI_POSITIONING}\n\n{FORBIDDEN_POLICY}\n\n"
        "Use HeiTang Governance Skills before and during coding tasks. Apply `prepare-task`, `checkpoint-task`, `run-skill`, `run-guard-profile`, and `before-complete`. "
        "Do not treat this as a plugin or cloud service. Never convert deferred or environment-blocked work into passed.\n",
    )
    _write(root / "CLAUDE.snippet.md", governance_block() + "\n")
    _write(root / "README.md", "# Claude Code-Compatible Rule Export\n\nThis is not a platform extension, cloud service, or automatic installer. Use the folder as local rules and run the `heitang-governance` CLI manually. Runtime gates are available through `run-skill` and `run-guard-profile --profile full`.\n")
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
    _write(root / "README.md", "# Generic Agent Rule Export (Legacy/Experimental)\n\nGeneric is retained for v0.7 compatibility and is not a v1.0 mainline target. Use as copied rules only. This is not a plugin.\n")
    _resources(root)
    _smoke_script(root)


def export_skill(target: str, output: Path) -> dict:
    aliases = {"claude": "claude-code"}
    target = aliases.get(target, target)
    if target not in {*TARGETS, "all"}:
        return {"status": "failed", "errors": [f"unsupported target: {target}"]}
    selected = TARGETS if target == "all" else (target,)
    layouts = {
        "codex": ("heitang-governance-codex-skill", _codex),
        "claude-code": ("heitang-governance-claude-code-skill", _claude),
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
        "skill_pack_stage": "project_level_governance_hardening_candidate",
        "files": files,
        "checksums": {item["path"]: item["sha256"] for item in files},
        "offline_capable": True,
        "network_required": False,
        "external_api_required": False,
        "project_01_touch_policy": "forbidden",
        "install_notes": "Copy or reference the adapter rules, then run heitang-governance manually.",
        "known_limits": ["Project-level hardening candidate", "Not a platform extension", "No external project writes"],
    }
    manifest_json.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    lines = ["# Adapter Rule Export Manifest", "", "Stage: `project_level_governance_hardening_candidate`", "", "## Files"]
    lines.extend(f"- `{item['path']}` `{item['sha256']}`" for item in files)
    manifest_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return manifest
