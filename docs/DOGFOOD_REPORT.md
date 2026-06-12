# Dogfood Report

The repository includes generic fixtures for:

- AnySearch-style external reference.
- n8n-style external runtime integration.
- false completion.
- env blocked evidence gate.
- baseline reused evidence gate.
- external reference-only case.

These fixtures are sanitized and do not copy Project_01 business code.

## v0.3 Readonly Audit

`examples/dogfood_project_01_readonly_audit/` models completion truth, evidence gate result, external integration decision, long-run checkpoint, UI/Core sync, and truth surface reports using sanitized fixtures.
