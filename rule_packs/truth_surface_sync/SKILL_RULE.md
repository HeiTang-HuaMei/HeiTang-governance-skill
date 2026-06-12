# Skill Rule: Truth Surface Sync

Problem: README, changelog, roadmap, ledger, version, and release wording drift apart.

Scope: check project truth surfaces for status and version consistency.

Inputs: repository root.

Outputs: `truth_surface_report.json`.

Checks: stable/candidate confusion, README language mismatch, changelog/roadmap mismatch, ledger/docs mismatch, old version text, release-ready wording, skipped/deferred written as passed.

Failure modes: premature release claim, stale roadmap, localized README drift, hidden deferred work.

When to use: before completing a phase or publishing status.

When not to use: for code-only behavior validation.
