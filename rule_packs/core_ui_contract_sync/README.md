# Core UI Contract Sync

Problem: UI and core behavior drift when surfaces evolve separately.

Scope: compare core contracts, UI-facing configuration, and documented behavior.

Inputs: core manifest, UI manifest, shared schema, evidence gates.

Outputs: drift report with passed, failed, deferred, or not impacted status.

Checks: schema parity, option naming, default values, error semantics, test coverage.

Failure modes: UI exposes stale options, core changes without UI update, tests cover only one layer.

When to use: after core or UI contract changes.

When not to use: repositories with no UI or UI-adjacent contract.
