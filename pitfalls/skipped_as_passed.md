# Skipped As Passed

- Pitfall ID: `skipped_as_passed`
- Problem Pattern: A skipped or deferred gate is counted as passed.
- Common Wrong Claim: "All tests passed" when some did not run.
- Correct Judgment: `deferred`, `env_blocked`, or `failed`.
- Prevention Rule: Preserve per-gate status and exit code.
- Required Checks: Result JSON, logs, skip reason.
- Skill: `evidence_test_gate_guard`
- CLI Gate: `run-evidence-gate`
- Before-Complete Blocker: Any non-passed gate is summarized as passed.
