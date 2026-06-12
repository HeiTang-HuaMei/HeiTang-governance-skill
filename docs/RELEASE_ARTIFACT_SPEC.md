# Release Artifact Spec

Build locally:

```powershell
python scripts\build_release_artifact.py
```

Verify locally:

```powershell
python scripts\verify_release_artifact.py
```

Verification checks zip presence, wheel/sdist presence, checksum integrity, forbidden zip members, local venv install, CLI smoke, and sanitized example execution.
