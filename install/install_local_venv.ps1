$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Venv = Join-Path $Root ".venv"
$Wheel = Get-ChildItem -Path (Join-Path $Root "dist") -Filter "heitang_codex_governance_skills-*.whl" | Select-Object -First 1
if (-not $Wheel) {
  throw "No wheel found under dist/."
}
python -m venv $Venv
& (Join-Path $Venv "Scripts\python.exe") -m pip install --no-index $Wheel.FullName
& (Join-Path $Venv "Scripts\heitang-governance.exe") --help
