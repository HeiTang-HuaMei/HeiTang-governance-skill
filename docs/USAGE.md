# Usage

```bash
heitang-governance audit-completion --target examples/completion_audit/real_integration
heitang-governance init-longrun --target .tmp/longrun
heitang-governance validate-longrun --target .tmp/longrun
heitang-governance run-evidence-gate --name unit --command "python -m pytest"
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

## Package Build

```bash
python scripts/build_release_artifact.py
python scripts/verify_release_artifact.py
python scripts/verify_detached_zip_install.py
python scripts/check_artifact_reproducibility.py
heitang-governance check-version-consistency --target . --output artifacts/release/v0.6
heitang-governance export-skill --target all --output dist/skills
python scripts/build_skill_exports.py
python scripts/verify_skill_exports.py
heitang-governance prepare-task --profile full --task-file examples/preventive_task/task.json --output .tmp/task
heitang-governance checkpoint-task --task-state .tmp/task --stage implementation
heitang-governance before-complete --task-state .tmp/task
heitang-governance run-guard-profile --profile full --task-file examples/preventive_task/task.json --output .tmp/task
```
