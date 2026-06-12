from __future__ import annotations

import json
import tomllib

from final_gate_common import ROOT, write_report


def main() -> int:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    init_text = (ROOT / "src" / "heitang_governance" / "__init__.py").read_text(encoding="utf-8")
    skill_pack = json.loads((ROOT / "SKILL_PACK.json").read_text(encoding="utf-8"))
    public = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in [ROOT / "README.md", ROOT / "README.en.md", ROOT / "START_HERE.md", ROOT / "START_HERE.en.md", ROOT / "docs" / "zh-CN" / "COMMERCIAL_RELEASE.md", ROOT / "docs" / "en" / "COMMERCIAL_RELEASE.md"])
    checks = {
        "pyproject_version_1_0_0": pyproject["project"]["version"] == "1.0.0",
        "init_version_1_0_0": '__version__ = "1.0.0"' in init_text,
        "skill_pack_stage_commercial_stable_release": skill_pack.get("stage") == "commercial_stable_release",
        "public_docs_no_candidate_positioning": "commercial hardening candidate" not in public.lower() and "commercial candidate" not in public.lower(),
        "changelog_contains_v1_0_0": "## v1.0.0" in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8") and "## v1.0.0" in (ROOT / "CHANGELOG.en.md").read_text(encoding="utf-8"),
        "no_version_conflict": "0.5.0a0" not in public,
    }
    return write_report("version_freeze_report", checks)


if __name__ == "__main__":
    raise SystemExit(main())
