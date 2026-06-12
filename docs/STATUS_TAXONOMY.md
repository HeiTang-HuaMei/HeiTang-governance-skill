# Status Taxonomy

- `passed`: executable check completed successfully.
- `failed`: executable check ran and failed.
- `deferred`: explicitly postponed, never counted as passed.
- `env_blocked`: environment prerequisite is missing.
- `tool_unavailable`: required local tool cannot be found.
- `baseline_reused`: previous baseline is reused with an explicit baseline id.
- `invalid_claim`: claim contradicts evidence or hides missing evidence.
- `not_impacted`: change does not affect the gate scope.
