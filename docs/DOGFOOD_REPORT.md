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

## v0.4 Sanitized Expansion

The v0.4 examples add Project_01-style but sanitized fixtures for release scope, environment blockers, Core/UI drift, and invalid completion claims. They do not read, scan, write to, or fix Project_01.

## v0.5 Offline Smoke

The release verifier installs the local wheel into a temporary venv and runs CLI help plus a sanitized env dependency example. No Project_01 access is used.

## v0.6 Detached Smoke

The detached verifier extracts the zip into a fresh temporary directory, installs from the wheel inside that detached bundle, and runs the sanitized example without relying on the source repository path.
