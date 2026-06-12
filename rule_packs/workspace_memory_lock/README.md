# Workspace Memory Lock

Problem: long-running Codex sessions lose task memory, evidence location, and current plan state.

Scope: lock the active workspace goal, plan, checkpoint, and recovery notes.

Inputs: task state, plan lock, checkpoint, heartbeat, ledger.

Outputs: workspace memory report.

Checks: current goal, active item, next action, blockers, evidence paths, resume instructions.

Failure modes: oral completion, lost checkpoint, stale plan, wrong workspace continuation.

When to use: before long tasks and after interruptions.

When not to use: short one-command tasks.
