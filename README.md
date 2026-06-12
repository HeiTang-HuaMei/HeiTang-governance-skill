# HeiTang Codex Governance Skills

Reusable governance skills distilled from Codex project-operation failure modes: premature completion claims, long-task interruption loss, missing test evidence, accidental external integration, document truth drift, and UI/Core drift.

This is not a business runtime project. It does not depend on HeiTang KB Forge and does not modify Project_01.

Status: v0.8 Six-Skill Preventive Core alpha.

This is detached zip install verified and offline executable package verified. It is not a formal release, stable, release ready, production ready, GitHub ready, or PyPI ready.
This repository does not scan, write to, fix, or audit Project_01.

Product positioning: Codex + Claude Code six-skill preventive governance core.

The `heitang-governance` CLI is the only real execution entrypoint. Codex-compatible, Claude-compatible, and generic exports are rules, checklists, snippets, usage notes, and offline smoke scripts. They are not plugins, IDE plugins, automatic installers, or platform-native integrations.

The default Full Guard Profile prevents scope drift, false implementation claims, weak evidence, exaggerated integration, repeated pitfalls, and long-run context loss before completion.

## v0.2 Scope

- `heitang-codex-completion-auditor`
- `heitang-codex-longrun-guard`
- `heitang-evidence-gate-runner`
- `external_integration_judge`
- `stability_gate`
- `truth_surface_sync`

## CLI

```bash
heitang-governance audit-completion --target examples/completion_audit/real_integration
heitang-governance init-longrun --target .tmp/longrun
heitang-governance validate-longrun --target .tmp/longrun
heitang-governance run-evidence-gate --name compile --command "python -m compileall src"
heitang-governance judge-external-integration --target examples/external_integration/real
heitang-governance check-truth-surface --target .
heitang-governance append-heartbeat --state-dir .tmp/longrun --phase resume --status recovered
heitang-governance summarize-gate --gate-dir .evidence_gate
heitang-governance plan-stability-gate --change-manifest examples/stability/change_manifest.json --output .tmp/stability
heitang-governance validate-report --report report.json --schema schema.json
heitang-governance build-audit-ledger --reports examples/dogfood_project_01_readonly_audit/expected --output .tmp/ledger
heitang-governance check-workspace-memory-lock --target . --output .tmp/memory
heitang-governance check-core-ui-contract --target examples/dogfood_project_01_readonly_audit/core_ui_contract --output .tmp/core-ui
heitang-governance classify-env-dependency --target examples/dogfood_project_01_style_env_blocked --output .tmp/env
heitang-governance check-release-scope --target examples/dogfood_project_01_style_release_scope --output .tmp/release
```

## Local Package

```powershell
python scripts\build_release_artifact.py
python scripts\verify_release_artifact.py
python scripts\verify_detached_zip_install.py
python scripts\check_artifact_reproducibility.py
python scripts\build_skill_exports.py
python scripts\verify_skill_exports.py
.\install\install_local_venv.ps1
.\install\smoke_windows.ps1
```

## Validation

```bash
python -m pytest
python -m compileall .
git diff --check
```
