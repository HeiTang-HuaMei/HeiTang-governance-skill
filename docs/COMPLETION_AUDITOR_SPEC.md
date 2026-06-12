# Completion Auditor Spec

Completion Auditor checks seven layers:

1. L1 docs: goal, boundary, report.
2. L2 data: schema, manifest, ledger.
3. L3 implementation: real code module.
4. L4 entrypoint: CLI, API, UI, or provider adapter.
5. L5 tests: positive, negative, and regression coverage.
6. L6 evidence: smoke, validation output, or result JSON.
7. L7 governance: ledger, audit, registry, or plan lock sync.

It emits `completion_truth_report.json` and `completion_truth_report.md` when an output directory is provided.
