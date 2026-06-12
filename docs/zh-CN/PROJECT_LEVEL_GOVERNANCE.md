# 项目级治理

项目级治理让规则随目标仓库存在：Codex 读取 `AGENTS.md`，Claude Code 读取 `CLAUDE.md`，`.heitang-governance/` 保存 Full Guard、六个 Skill 和策略。运行 `init-project` 后，任务按 prepare、checkpoint、before-complete、archive 推进，因此治理发生在任务前和执行中，而不只是事后审计。默认 dry-run，`--apply` 才写入。
