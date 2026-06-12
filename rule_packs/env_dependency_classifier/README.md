# Env Dependency Classifier

Problem: missing tools, credentials, and services are often mislabeled as failed tests or passed gates.

Scope: classify environment-dependent checks as passed, failed, env_blocked, or tool_unavailable.

Inputs: command manifest, required tools, required files, environment notes.

Outputs: dependency classification report.

Checks: tool availability, local file prerequisites, optional service state, reproducibility notes.

Failure modes: missing dependency reported as product failure, unavailable tool hidden as skipped, blocked gate marked passed.

When to use: before running evidence gates with external prerequisites.

When not to use: pure in-process checks with no environment dependency.
