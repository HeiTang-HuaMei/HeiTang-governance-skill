from __future__ import annotations


SIX_SKILLS = [
    "longrun_guard",
    "scope_plan_lock_guard",
    "implementation_reality_guard",
    "evidence_test_gate_guard",
    "integration_boundary_guard",
    "pitfall_memory_guard",
]


def full_profile() -> dict:
    return {
        "profile_id": "full",
        "enabled_skills": SIX_SKILLS,
        "default": True,
        "mode": "preventive",
        "lifecycle": ["prepare", "checkpoint", "before_complete", "archive"],
    }


def get_profile(profile_id: str) -> dict:
    if profile_id != "full":
        return {"status": "failed", "errors": ["only full profile is supported as the default v0.8 path"]}
    return {"status": "passed", **full_profile()}
