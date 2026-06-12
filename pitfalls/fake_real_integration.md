# Fake Real Integration

- Pitfall ID: `fake_real_integration`
- Problem Pattern: A reference, adapter, or document is described as integrated runtime behavior.
- Common Wrong Claim: "Real integration" without execution evidence.
- Correct Judgment: `reference_only` or `needs_strengthening`.
- Prevention Rule: Require dependency, entrypoint, and runtime proof.
- Required Checks: Contract, adapter, invocation, result.
- Skill: `integration_boundary_guard`
- CLI Gate: `before-complete`
- Before-Complete Blocker: Claimed and actual integration levels differ.
