# LongRun Guard

LongRun Guard classifies rate limiting, quota exhaustion, request overload, and transient connection failures as resumable operational states rather than code failures.

It cannot bypass platform quotas or guarantee uninterrupted execution.

`auto_approve_requests` defaults to `false`; destructive, external, cross-project, release, upload, secret, API, and system-configuration actions are always forbidden.
