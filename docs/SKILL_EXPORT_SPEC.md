# Multi-Adapter Rule Export Spec

Targets:

- Codex
- Claude Code
- Generic vibe coding agents (legacy/experimental)

Every export includes rules, README guidance, governance resources, an explicit forbidden-project policy, and CLI usage guidance. All exports include offline-only smoke scripts.

Codex and Claude Code are the v0.8 mainline adapters. Generic remains available for compatibility, but it is not the primary preventive-governance path.

The `heitang-governance` CLI is the only executable governance entrypoint. Exports are not plugins, IDE plugins, native extensions, automatic installers, or marketplace integrations.

The export manifest records files and SHA256 checksums. Exports must not include `.git`, caches, temporary files, external project files, or network-calling scripts.
