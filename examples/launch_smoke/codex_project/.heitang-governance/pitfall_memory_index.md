# Pitfall Memory Index

| Pitfall ID | Task Type | Trigger | Skill | Before-Complete Check |
|---|---|---|---|---|
| oral_completion | all | completion claim lacks evidence | implementation_reality_guard | evidence present |
| fake_real_integration | integration | reference called integrated | integration_boundary_guard | runtime integration evidence |
| env_blocked_as_failed | testing | environment blocker confused with code failure | evidence_test_gate_guard | truthful status |
| skipped_as_passed | testing | skipped gate called passed | evidence_test_gate_guard | exit code and status |
| ui_static_as_runtime | UI | static asset called runtime | integration_boundary_guard | runtime proof |
| release_scope_drift | release | new scope during hardening | scope_plan_lock_guard | scope lock |
| longrun_context_loss | long-running | missing checkpoint | longrun_guard | resume evidence |
| truth_surface_drift | documentation | status surfaces disagree | pitfall_memory_guard | truth sync |
| full_gate_exit_code_loss | testing | gate exit code missing | evidence_test_gate_guard | exit code preserved |
| forbidden_project_touch | all | forbidden path accessed | scope_plan_lock_guard | zero forbidden touch |
| external_runtime_overclaim | integration | external runtime overstated | integration_boundary_guard | runtime boundary proof |
| docs_truth_surface_conflict | documentation | README and release state conflict | pitfall_memory_guard | truth surfaces agree |
