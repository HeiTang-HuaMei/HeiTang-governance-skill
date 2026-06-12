# LongRun Guard

LongRun Guard 不能绕过平台额度，也不能保证永不出现 429。它通过 checkpoint、retry 状态、`wait_resume` 和恢复协议保存任务，让额度恢复、连接恢复或重试成功后从已知状态继续。使用 `checkpoint-task` 记录阶段，不把等待状态写成完成。
