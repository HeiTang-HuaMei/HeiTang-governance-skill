# Skill Rule: External Integration Judge

Problem: external projects are often referenced, rated, benchmarked, or templated without being truly integrated.

Scope: classify external integration claims using registry, contract inclusion, capability fusion, and runtime evidence.

Inputs: target directory, governance manifest, contract files, adapters, runtime evidence.

Outputs: `external_integration_report.json` with status, layers, and reasons.

Checks: rating is not implementation status; benchmark is not runtime; template is not executable; adapter is not runtime evidence; stale verification is invalid; missing dependency is not passed or failed; runtime requires install/import/execute/input/output/failure evidence.

Failure modes: false real integration, long-hanging verification, missing dependency mislabeled as failed, external boundary risk.

When to use: before claiming an external project is integrated.

When not to use: for internal-only feature completion without external dependency claims.
