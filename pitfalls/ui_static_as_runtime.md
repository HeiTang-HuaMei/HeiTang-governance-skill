# UI Static As Runtime

- Pitfall ID: `ui_static_as_runtime`
- Problem Pattern: Static UI assets are treated as runtime integration.
- Common Wrong Claim: "UI is integrated" from screenshots or files alone.
- Correct Judgment: Static evidence proves only static presence.
- Prevention Rule: Require runtime invocation and displayed data evidence.
- Required Checks: Runtime path, contract, live result.
- Skill: `integration_boundary_guard`
- CLI Gate: `before-complete`
- Before-Complete Blocker: Runtime claim has only static evidence.
