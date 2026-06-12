# Full Gate Exit Code Loss

- Pitfall ID: `full_gate_exit_code_loss`
- Problem Pattern: A full gate summary loses its process exit code.
- Common Wrong Claim: "Gate passed" based on log text.
- Correct Judgment: Missing exit code makes the claim invalid.
- Prevention Rule: Record exit code with every gate result.
- Required Checks: Command, exit code, result JSON, log head and tail.
- Skill: `evidence_test_gate_guard`
- CLI Gate: `run-evidence-gate`
- Before-Complete Blocker: Exit code or result file absent.
