from pathlib import Path

from heitang_governance.core import audit_completion


def test_real_integration_fixture():
    root = Path(__file__).parents[1] / "examples" / "real_integration"
    assert audit_completion(root)["status"] == "real_integration"
