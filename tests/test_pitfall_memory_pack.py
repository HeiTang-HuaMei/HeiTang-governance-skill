from pathlib import Path


PITFALLS = [
    "oral_completion",
    "fake_real_integration",
    "env_blocked_as_failed",
    "skipped_as_passed",
    "ui_static_as_runtime",
    "release_scope_drift",
    "longrun_context_loss",
    "truth_surface_drift",
    "full_gate_exit_code_loss",
    "forbidden_project_touch",
    "external_runtime_overclaim",
    "docs_truth_surface_conflict",
]


def test_pitfall_memory_pack_is_complete():
    for pitfall in PITFALLS:
        text = (Path("pitfalls") / f"{pitfall}.md").read_text(encoding="utf-8")
        for heading in ["Pitfall ID", "Problem Pattern", "Common Wrong Claim", "Correct Judgment", "Prevention Rule", "Required Checks", "Skill", "CLI Gate", "Before-Complete Blocker"]:
            assert heading in text
