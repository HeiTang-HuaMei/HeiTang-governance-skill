# Start Here

[中文](START_HERE.md) | English

This guide provides an accessible project setup path for Codex, Claude Code, and non-code users.

## Codex Setup

Run `init-project --platform codex` to review the dry run, then add `--apply`. The managed rules are placed in `AGENTS.md`.

## Claude Code Setup

Use `--platform claude-code`. Rules are placed in `CLAUDE.md`, while the local CLI remains the execution entrypoint.

## Default Full Guard Profile

Full Guard enables all six skills across preparation, long-task checkpoints, and the completion gate.

## Why This Is Not a Plugin

The project uses transparent, offline, auditable CLI commands and rule files. It does not depend on a platform extension or cloud service.

## Why init-project Is Needed

It creates consistent project configuration and updates only a marked instruction block without replacing user content.

## Verification

Run `heitang-governance verify-project-governance --target <project>` and inspect the JSON and Markdown reports.

## 429, Quota, and Overload

LongRun Guard does not bypass quota limits. It records checkpoints and recovery actions so work can continue when conditions recover.

## Completion and Test Evidence

Use the `before-complete` report to verify implementation, entrypoints, tests, logs, and boundaries. Every gate should preserve its command, exit code, result JSON, and log summary.

## Preventing Repeated Pitfalls

Pitfall Memory Pack loads relevant rules before work, detects repeated patterns during execution, and blocks unsupported completion claims.
