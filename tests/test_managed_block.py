from heitang_governance.project_setup.managed_block import BEGIN, render_managed_block


def test_managed_block_is_idempotent_and_preserves_user_text():
    first = render_managed_block("# User title\n\nKeep this.\n")["content"]
    second = render_managed_block(first)["content"]
    assert first == second
    assert "# User title" in second
    assert "Keep this." in second
    assert second.count(BEGIN) == 1


def test_multiple_managed_blocks_need_fix():
    block = render_managed_block("")["content"]
    assert render_managed_block(block + block)["status"] == "needs_fix"
