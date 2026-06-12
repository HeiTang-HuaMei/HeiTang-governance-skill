# HeiTang Codex Governance Skills

Reusable governance skills distilled from Codex project-operation failure modes: premature completion claims, long-task interruption loss, missing test evidence, accidental external integration, document truth drift, and UI/Core drift.

This is not a business runtime project. It does not depend on HeiTang KB Forge and does not modify Project_01.

## Phase 1 Scope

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
```

## Validation

```bash
python -m pytest
python -m compileall .
git diff --check
```
