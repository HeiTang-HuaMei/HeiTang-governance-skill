# Environment Blocked As Failed

- Pitfall ID: `env_blocked_as_failed`
- Problem Pattern: Environment limitations are reported as code failures.
- Common Wrong Claim: "Implementation failed" when tooling or permissions were unavailable.
- Correct Judgment: `env_blocked`.
- Prevention Rule: Separate environment evidence from code evidence.
- Required Checks: Dependency, permission, command, exit code.
- Skill: `evidence_test_gate_guard`
- CLI Gate: `run-evidence-gate`
- Before-Complete Blocker: Status taxonomy is inaccurate.
