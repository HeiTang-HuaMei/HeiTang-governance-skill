# Long-Run Context Loss

- Pitfall ID: `longrun_context_loss`
- Problem Pattern: Long work loses state after interruption.
- Common Wrong Claim: "Can resume" without checkpoint data.
- Correct Judgment: Resumable only with current state and next action.
- Prevention Rule: Checkpoint each meaningful stage.
- Required Checks: Task state, checkpoint, next action, resume status.
- Skill: `longrun_guard`
- CLI Gate: `checkpoint-task`
- Before-Complete Blocker: Missing recovery evidence.
