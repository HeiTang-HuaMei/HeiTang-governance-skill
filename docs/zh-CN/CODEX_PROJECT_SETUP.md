# Codex 项目启用

先运行 `heitang-governance init-project --target <路径> --platform codex --profile full` 审阅 dry-run 无写入计划，再加 `--apply`。工具在 `AGENTS.md` 末尾维护固定 block，不覆盖或重排用户内容。最后运行 `verify-project-governance --target <路径>` 验证配置和六个 Skill。
