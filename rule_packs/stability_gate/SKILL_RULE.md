# Skill Rule: Stability Gate

Problem: projects confuse narrow checks with full stability and lose baseline evidence.

Scope: plan Fast Gate, Campaign Gate, or Full Stability Gate from changed files.

Inputs: change manifest with changed files, release candidate flag, baseline id.

Outputs: `stability_gate_plan.json` and `stability_gate_plan.md`.

Checks: changed-file impact map, baseline reuse, not impacted docs, chunked full gate, release blocker scan.

Failure modes: overclaiming full stability, reusing baseline without id, skipping release blocker scan.

When to use: after item completion, before campaign closure, or before version freeze.

When not to use: when a single command result should be recorded by Evidence Gate Runner instead.
