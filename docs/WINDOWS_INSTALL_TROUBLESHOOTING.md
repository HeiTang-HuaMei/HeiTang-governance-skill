# Windows Install Troubleshooting

1. Python not found: install or select a local Python 3.10+ interpreter before running the scripts.
2. Venv creation fails: verify the Python installation includes `venv` and the target folder is writable.
3. PowerShell execution policy blocks scripts: run the script with an appropriate local process policy approved by your administrator.
4. Wheel not found: rebuild with `python scripts\build_release_artifact.py`.
5. CLI command not found: use `.venv\Scripts\heitang-governance.exe` directly and rerun installation.
6. Paths contain spaces: keep paths quoted; the provided PowerShell scripts use `Join-Path`.
7. SHA256 mismatch: discard the local artifact and rebuild it from the clean Project_02 source.
8. Wrong extraction level: the unpacked root must contain `pyproject.toml`, `dist`, `install`, and `examples`.
9. Offline pip cannot download dependencies: use `--no-index` and the bundled wheel. The package has no external runtime dependencies.
10. Rerun smoke with `.\install\smoke_windows.ps1`.

No recovery step requires Project_01, an external API, or network access.
