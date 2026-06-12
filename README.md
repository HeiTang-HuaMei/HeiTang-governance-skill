# HeiTang Governance Skills

中文 | [English](README.en.md)

HeiTang Governance Skills 是面向 Codex / Claude Code 的项目级 6-Skill AI 编程治理包。它通过 Full Guard Profile、Six-Skill Runtime Gates、LongRun Runtime Controller、QA-grade Evidence & Test Gate 和 Pitfall Memory Pack，帮助用户在任务前、执行中、完成前减少长任务失控、假完成、漏测试、假接入、目标漂移和重复踩坑。

## 项目定位

这是以 `heitang-governance` CLI 为真实执行入口的本地治理工具包。v1.0.0 是 commercial stable release。

## 解决什么问题

它把范围锁定、实现真实性、测试证据、接入边界、长任务恢复和历史坑规则放进同一条可验证生命周期。

## 支持平台

主线支持 Codex 项目的 `AGENTS.md` 与 Claude Code 项目的 `CLAUDE.md`。它不是插件、不是 marketplace 包、不是云服务。

## 六个 Governance Skills

LongRun Guard、Scope & Plan Lock Guard、Implementation Reality Guard、Evidence & Test Gate Guard、Integration Boundary Guard、Pitfall Memory Guard。

## Full Guard Profile

默认全开六个 Skill，并执行 `prepare`、`checkpoint`、`before_complete`、`archive` 生命周期。单独运行 Skill 仅用于高级诊断。

## 快速开始

```powershell
heitang-governance init-project --target <项目路径> --platform codex --profile full
heitang-governance init-project --target <项目路径> --platform codex --profile full --apply
heitang-governance verify-project-governance --target <项目路径>
```

不传 `--apply` 时默认 dry-run，不写目标项目。

## Codex 项目启用

使用 `--platform codex`，审阅计划后执行 `--apply`。工具只管理 `AGENTS.md` 的 HeiTang managed block，并保留用户原文。

## Claude Code 项目启用

使用 `--platform claude-code`。工具写入 `CLAUDE.md` managed block 和 `.heitang-governance/` 配置，不声称平台原生集成。

## 常见防坑规则

没有证据不能说完成；测试不足不能说 passed；`reference_only` 不能说 `real_integration`；`env_blocked`、`skipped`、`deferred` 不能写成 passed；Project_01 永久禁止触碰。

## LongRun Guard 边界

LongRun Guard 不能绕过平台额度，也不能保证永不出现 429。它保存 checkpoint、恢复协议和下一步动作，让任务在条件恢复后继续。

## 商用版路线

v1.0.0 已完成项目级治理、Six-Skill Runtime Gates、双语文档和商业发布 gate。后续发布应继续通过 security、public repository、release artifact 和 governance effectiveness gates。

## 安全与隐私

默认 dry-run；不联网、不读取密钥、不上传数据、不自动 push、tag 或 release。详见 [SECURITY.md](SECURITY.md)。

## License

见 [LICENSE](LICENSE)。
