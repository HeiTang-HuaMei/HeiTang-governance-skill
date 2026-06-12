# HeiTang Governance Skills

[中文](README.md) | English

HeiTang Governance Skills is a project-level six-skill AI coding governance package for Codex and Claude Code. It reduces long-task state loss, unsupported completion claims, missing test evidence, integration overclaims, scope drift, and repeated failure patterns through prevention, checkpoints, and completion gates.

## Positioning

The `heitang-governance` CLI is the executable entrypoint. v0.9 is a commercial hardening candidate; v1.0 is the commercial stable release target.

## Problems Addressed

The toolkit combines scope locking, implementation reality, evidence-grade testing, integration boundaries, long-run recovery, and pitfall memory in one verifiable lifecycle.

## Supported Platforms

The mainline targets are Codex through `AGENTS.md` and Claude Code through `CLAUDE.md`. This is not a plugin, not a marketplace package, and not a cloud service.

## Six Governance Skills

LongRun Guard, Scope & Plan Lock Guard, Implementation Reality Guard, Evidence & Test Gate Guard, Integration Boundary Guard, and Pitfall Memory Guard.

## Full Guard Profile

Full Guard enables all six skills and the `prepare`, `checkpoint`, `before_complete`, and `archive` lifecycle by default. Individual skill execution is an advanced diagnostic path.

## Quick Start

```powershell
heitang-governance init-project --target <project> --platform codex --profile full
heitang-governance init-project --target <project> --platform codex --profile full --apply
heitang-governance verify-project-governance --target <project>
```

Without `--apply`, initialization is a no-write dry run.

## Codex and Claude Code Setup

Use `--platform codex` for `AGENTS.md` or `--platform claude-code` for `CLAUDE.md`. Managed blocks preserve user-owned text and update only the marked governance region.

## Core Prevention Rules

No evidence means no completion claim. Insufficient testing is not passed. `reference_only` is not `real_integration`. `env_blocked`, `skipped`, and `deferred` remain distinct. Project_01 is always forbidden.

## LongRun Guard Boundary

LongRun Guard does not bypass quota limits or guarantee the absence of 429 responses. It preserves checkpoints, recovery instructions, and next actions so work can resume after conditions recover.

## Commercial Route

v0.9 establishes project-level hardening and bilingual documentation. v1.0 requires security, public repository, release candidate, and governance effectiveness gates.

## Security and License

The default is dry-run. The toolkit does not access the network, read secrets, upload data, or run push, tag, or release operations. See [SECURITY.md](SECURITY.md) and [LICENSE](LICENSE).
