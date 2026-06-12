# Installation

From an unpacked v0.5 zip on Windows:

```powershell
.\install\install_local_venv.ps1
.\install\smoke_windows.ps1
```

The installer creates `.venv` and installs from the local wheel in `dist/` with `--no-index`.

No network, external API, or Project_01 access is required.

See `WINDOWS_INSTALL_TROUBLESHOOTING.md` and `OFFLINE_INSTALL_RECOVERY.md` for local recovery procedures.
