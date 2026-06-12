from heitang_governance.guards.pitfall_memory_guard import PITFALLS, evaluate_pitfalls, pitfall_rules


def test_core_pitfalls_loaded():
    assert len(PITFALLS) == 9
    assert len(pitfall_rules()) == 9


def test_repeated_pitfall_blocks():
    assert evaluate_pitfalls({"observed_pitfalls": ["oral_completion"]})["status"] == "failed"
