$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Exe = Join-Path $Root ".venv\Scripts\heitang-governance.exe"
if (-not (Test-Path $Exe)) {
  throw "heitang-governance.exe not found. Run install_local_venv.ps1 first."
}
& $Exe --help
& $Exe validate-report --help
& $Exe build-audit-ledger --help
& $Exe classify-env-dependency --help
& $Exe check-release-scope --help
& $Exe check-workspace-memory-lock --help
& $Exe check-core-ui-contract --help
& $Exe classify-env-dependency --target (Join-Path $Root "examples\dogfood_project_01_style_env_blocked")
