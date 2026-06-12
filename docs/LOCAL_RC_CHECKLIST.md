# Local RC Checklist

- [ ] Working tree clean before hardening.
- [ ] `python -m pytest` passed.
- [ ] `python -m compileall src skills tests examples rule_packs scripts install` passed.
- [ ] `python scripts\build_release_artifact.py` passed.
- [ ] `python scripts\verify_release_artifact.py` passed.
- [ ] Detached zip verification passed.
- [ ] Version consistency passed.
- [ ] Artifact reproducibility check passed.
- [ ] Project_01 untouched.
- [ ] No push, tag, release, GitHub upload, or PyPI publish.

This checklist supports local release-candidate hardening alpha only.
