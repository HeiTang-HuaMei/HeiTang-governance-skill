def retry_policy() -> dict:
    return {"retryable": ["rate_limited", "request_overloaded", "transient_connection_error"], "wait_resume": ["quota_exhausted"]}
