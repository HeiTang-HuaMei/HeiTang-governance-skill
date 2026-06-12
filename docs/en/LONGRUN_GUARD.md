# LongRun Guard

LongRun Guard does not bypass quota limits and cannot guarantee that 429 responses never occur. It preserves checkpoints, retry states, `wait_resume`, and recovery instructions so work can continue after quota, connection, or request conditions recover. Use `checkpoint-task` and never report a waiting state as completed.
