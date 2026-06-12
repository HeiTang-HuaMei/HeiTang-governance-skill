# HeiTang Codex Governance Skills

本项目把 Codex 协作中的治理问题抽象成可复用 Skill：完成审计、长任务守护、证据门禁，以及外部接入、稳定性门禁、truth surface 同步规则包。

本项目状态：v0.8 Six-Skill Preventive Core alpha。

这是 detached zip install verified 和 offline executable package verified。它不是正式 release、stable、release ready、production ready、GitHub ready 或 PyPI ready。
本仓库不扫描、不写入、不修复、不审计 Project_01。

产品定位：面向 Codex + Claude Code 的六技能预防式治理核心。

`heitang-governance` CLI 是唯一真实执行入口。Codex、Claude 和 Generic 导出内容只是规则、checklist、snippet、使用说明和离线 smoke 脚本，不是插件、IDE 插件、自动安装器或平台原生集成。

默认启用 Full Guard Profile，在任务前、执行中和完成前阻止范围漂移、假实现、弱证据、假接入、历史坑复发和长任务上下文丢失。

本项目不是业务项目，不依赖 KB Forge runtime，不修改 Project_01，不接外部 API，不做 UI。

## 第一阶段

- 生成可测试、可复用、可审计的 Skill 项目骨架。
- 提供最小 Python CLI、Markdown Skill 文档、JSON Schema、pytest 测试。
- 只保留通用化案例，不复制 Project_01 业务代码。

## 验证命令

```bash
python -m pytest
python -m compileall .
git diff --check
```
