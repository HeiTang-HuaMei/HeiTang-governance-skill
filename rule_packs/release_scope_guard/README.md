# Release Scope Guard

Problem: projects accidentally claim release readiness while still in candidate or alpha scope.

Scope: guard release wording, blockers, version freeze state, and tag readiness.

Inputs: roadmap, changelog, ledger, release checklist, gate summaries.

Outputs: release scope report.

Checks: release-ready wording, unresolved blockers, version consistency, deferred gates, unpublished status.

Failure modes: premature release, tag without full gate, alpha called stable.

When to use: before announcing, tagging, or publishing a release.

When not to use: ordinary local dogfood iteration.
