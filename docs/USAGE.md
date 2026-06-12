# Usage

```bash
heitang-governance audit-completion --target examples/completion_audit/real_integration
heitang-governance init-longrun --target .tmp/longrun
heitang-governance validate-longrun --target .tmp/longrun
heitang-governance run-evidence-gate --name unit --command "python -m pytest"
heitang-governance judge-external-integration --target examples/external_integration/real
heitang-governance check-truth-surface --target .
```
