# Offline Install Recovery

Use only files from the unpacked local bundle.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-index .\dist\heitang_codex_governance_skills-0.5.0a0-py3-none-any.whl
.\.venv\Scripts\heitang-governance.exe --help
```

If verification fails:

1. Confirm the wheel exists.
2. Validate `SHA256SUMS.txt`.
3. Confirm extraction produced one correct project root.
4. Remove the failed `.venv`.
5. Recreate the venv and reinstall with `--no-index`.
6. Run `.\install\smoke_windows.ps1`.

Do not fetch packages from the network, call external APIs, or use Project_01 as a recovery dependency.
