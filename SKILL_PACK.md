# HeiTang Codex Governance Skills Pack

Version: `0.5.0-alpha`

Stage: `cli_first_multi_adapter_governance_pack_alpha`

Entrypoint: `heitang-governance`

This skill pack is offline-capable, network-free, and does not require external APIs. Project_01 access is forbidden: this package does not scan, audit, fix, or write to Project_01.

Included skills:

- `heitang-codex-completion-auditor`
- `heitang-codex-longrun-guard`
- `heitang-evidence-gate-runner`

Included rule packs:

- `external_integration_judge`
- `stability_gate`
- `truth_surface_sync`
- `core_ui_contract_sync`
- `env_dependency_classifier`
- `test_suite_slimmer`
- `release_scope_guard`
- `workspace_memory_lock`
- `workspace_migration_guard`

Release flags: stable `false`, release ready `false`, GitHub ready `false`, PyPI ready `false`.

Product positioning: CLI-first governance toolkit with multi-adapter rule exports.

The `heitang-governance` CLI is the only real execution entrypoint. Codex, Claude, and generic folders contain rules, checklists, usage notes, and offline smoke scripts. They are not plugins or platform-native integrations.
