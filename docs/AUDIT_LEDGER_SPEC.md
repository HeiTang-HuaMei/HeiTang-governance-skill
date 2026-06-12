# Audit Ledger Spec

v0.3 introduces a cross-skill audit ledger that links Completion Auditor, Evidence Gate Runner, Truth Surface Sync, External Integration Judge, Workspace Memory Lock, and Core UI Contract Sync reports.

The ledger emits `audit_ledger.json` and `audit_ledger.md`.

v0.4 adds actionable issue fields:

- `severity`
- `owner`
- `next_action`
- `blocking`
- `due_stage`
- `source_report`
- `evidence_path`

Severity values:

- `P0_blocker`
- `P1_required`
- `P2_should_fix`
- `P3_backlog`
- `info`

Final verdicts:

- `accepted`
- `accepted_with_warnings`
- `needs_fix`
- `blocked_by_environment`
- `invalid_claim`

v0.3 is auditable-loop alpha. It is not stable, release ready, production ready, or GitHub ready.

v0.4 is operational-hardening alpha and still does not audit or fix Project_01.
