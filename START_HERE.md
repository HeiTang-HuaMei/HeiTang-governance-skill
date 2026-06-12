# 从这里开始

中文 | [English](START_HERE.en.md)

本页为 Codex、Claude Code 和非代码用户提供低门槛的项目启用流程。

## 我用 Codex，怎么启用？

先运行 `init-project --platform codex` 查看 dry-run，再加 `--apply`。规则写入 `AGENTS.md` 的 managed block。

## 我用 Claude Code，怎么启用？

把平台改为 `claude-code`。规则写入 `CLAUDE.md`，执行仍由本地 CLI 完成。

## 默认 Full Guard Profile

Full Guard 默认启用六个 Skill，覆盖任务准备、长任务 checkpoint 和完成前门禁。

## 为什么不是插件？

项目选择透明、离线、可审计的 CLI 和规则文件，不依赖平台扩展机制或云服务。

## 为什么需要 init-project？

它生成一致的项目配置，并安全更新 instruction 文件，不覆盖用户原文。

## 怎么验证？

运行 `heitang-governance verify-project-governance --target <项目路径>`，查看 JSON 和 Markdown 报告。

## 429、配额或请求过多

LongRun Guard 不能绕过额度。它记录 checkpoint 和恢复动作，等待条件恢复后继续。

## 怎么判断不是口头完成？

检查 `before-complete` 报告是否包含实现、入口、测试、日志和边界证据。

## 怎么看测试证据？

每个 gate 应保存命令、exit code、result JSON 和日志摘要，未执行的测试不能写成 passed。

## 怎么防止重复踩坑？

Pitfall Memory Pack 在任务前加载规则、执行中识别重复模式、完成前阻断同类错误。
