# External Runtime Overclaim

- Pitfall ID: `external_runtime_overclaim`
- Problem Pattern: External runtime capability is overstated.
- Common Wrong Claim: "Connected" when only configuration exists.
- Correct Judgment: Report the verified integration level.
- Prevention Rule: Require an executable external boundary test.
- Required Checks: Dependency, invocation, response, failure behavior.
- Skill: `integration_boundary_guard`
- CLI Gate: `judge-external-integration`
- Before-Complete Blocker: Runtime claim lacks boundary evidence.
