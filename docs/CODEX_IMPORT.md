# Codex Import

1. Build exports with `python scripts/build_skill_exports.py`.
2. Open `dist/skills/codex/heitang-governance-codex-skill/`.
3. Copy the relevant rules from `AGENTS.snippet.md` into the target project's `AGENTS.md`.
4. Keep `SKILL.md`, `resources/`, and the local smoke script together.
5. Run `scripts/run_governance_smoke.ps1`.
6. Confirm the forbidden path policy before any work.

This is a Codex-compatible rule export, not a plugin, native integration, automatic installer, or marketplace package. The CLI is the real execution entrypoint.
