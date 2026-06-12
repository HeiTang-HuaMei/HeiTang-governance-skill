from pathlib import Path


def test_detached_verifier_exists():
    assert Path("scripts/verify_detached_zip_install.py").exists()


def test_reproducibility_checker_exists():
    assert Path("scripts/check_artifact_reproducibility.py").exists()


def test_checklist_writer_exists():
    assert Path("scripts/write_local_rc_checklist.py").exists()


def test_recovery_docs_exist():
    assert Path("docs/WINDOWS_INSTALL_TROUBLESHOOTING.md").exists()
    assert Path("docs/OFFLINE_INSTALL_RECOVERY.md").exists()


def test_local_rc_checklist_exists():
    assert Path("docs/LOCAL_RC_CHECKLIST.md").exists()


def test_skill_pack_stage_is_supported_export_stage():
    text = Path("SKILL_PACK.json").read_text(encoding="utf-8")
    assert '"stage": "cli_first_multi_adapter_governance_pack_alpha"' in text
