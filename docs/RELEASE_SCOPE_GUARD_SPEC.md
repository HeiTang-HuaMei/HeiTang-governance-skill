# Release Scope Guard Spec

v0.4 upgrades `release_scope_guard` to runtime.

Statuses:

- `passed`
- `accepted_with_warnings`
- `needs_fix`
- `invalid_scope`
- `invalid_claim`

Inputs:

- `version_plan.json`
- `release_scope_lock.json`
- `change_manifest.json`
- `roadmap_state.json`

The guard prevents release-scope drift, release-ready claims without gate evidence, and new runtime feature creep during release or candidate phases.

v0.4 is operational-hardening alpha. It is not stable, release ready, production ready, or GitHub ready.
