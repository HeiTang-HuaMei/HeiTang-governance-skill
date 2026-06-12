# Forbidden Project Touch

- Pitfall ID: `forbidden_project_touch`
- Problem Pattern: Work enters or writes a forbidden project.
- Common Wrong Claim: "Read-only inspection is harmless."
- Correct Judgment: Project_01 access is always blocked.
- Prevention Rule: Reject forbidden paths before filesystem access.
- Required Checks: Resolved target path and scope lock.
- Skill: `scope_plan_lock_guard`
- CLI Gate: `init-project`
- Before-Complete Blocker: Any forbidden-project touch.
