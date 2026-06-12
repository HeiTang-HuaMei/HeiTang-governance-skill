# Multi-Adapter Rule Export Spec

Targets:

- Codex
- Claude
- Generic vibe coding agents

Every export includes rules, README guidance, governance resources, an explicit forbidden-project policy, and CLI usage guidance. Codex and Claude exports include offline-only smoke scripts.

The `heitang-governance` CLI is the only executable governance entrypoint. Exports are not plugins, IDE plugins, native extensions, automatic installers, or marketplace integrations.

The export manifest records files and SHA256 checksums. Exports must not include `.git`, caches, temporary files, external project files, or network-calling scripts.
