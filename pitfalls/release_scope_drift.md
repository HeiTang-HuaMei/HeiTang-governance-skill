# Release Scope Drift

- Pitfall ID: `release_scope_drift`
- Problem Pattern: New features enter a hardening or release scope.
- Common Wrong Claim: "Required for release" without scope evidence.
- Correct Judgment: Out-of-scope work is deferred.
- Prevention Rule: Lock scope before implementation.
- Required Checks: Plan, version scope, change manifest.
- Skill: `scope_plan_lock_guard`
- CLI Gate: `check-release-scope`
- Before-Complete Blocker: Undeclared scope expansion.
