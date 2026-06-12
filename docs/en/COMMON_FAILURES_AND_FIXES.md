# Common Failures and Fixes

A dry run not writing files is expected; add `--apply` explicitly to write. Merge multiple managed blocks into one. Fix each reported error before rerunning verification. For 429 or quota conditions, checkpoint and wait for recovery; do not relabel the state as passed or attempt to bypass platform limits.
