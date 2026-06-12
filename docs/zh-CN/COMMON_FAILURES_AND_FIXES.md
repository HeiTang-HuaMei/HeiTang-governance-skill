# 常见失败与修复

dry-run 未写文件是预期行为；需要写入时显式加 `--apply`。多个 managed block 应人工合并为一个。`needs_fix` 报告应按 errors 修复后重跑验证。429 或配额问题应 checkpoint 并等待恢复，不能改写为 passed，也不能尝试绕过平台限制。
