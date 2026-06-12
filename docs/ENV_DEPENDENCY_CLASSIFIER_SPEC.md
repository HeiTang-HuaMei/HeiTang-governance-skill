# Env Dependency Classifier Spec

v0.4 upgrades `env_dependency_classifier` to runtime.

Statuses:

- `code_failed`
- `env_blocked`
- `tool_unavailable`
- `dependency_missing`
- `optional_backend_blocked`
- `deferred`
- `passed`

Inputs:

- `command_result.json`
- `environment_manifest.json`
- `dependency_manifest.json`
- `tooling_report.json`

Outputs:

- `env_dependency_report.json`
- `env_dependency_report.md`

This rule separates code failures from environment blockers. It does not scan, fix, or write to Project_01.
