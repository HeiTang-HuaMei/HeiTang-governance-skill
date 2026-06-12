# Test Suite Slimmer

Problem: large suites are often run blindly, wasting time and hiding focused validation needs.

Scope: select the narrowest credible test set from changed files and risk level.

Inputs: changed files, historical failures, gate target, risk tags.

Outputs: recommended focused test plan and deferred full-gate note.

Checks: direct test mapping, regression relevance, slow suite boundaries, full-gate escalation.

Failure modes: shape tests replacing behavior tests, over-narrow checks, omitted regression.

When to use: during iterative development before campaign or full gate.

When not to use: release freeze where full stability gate is required.
