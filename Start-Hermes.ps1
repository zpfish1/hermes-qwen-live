$ErrorActionPreference = "Stop"
$repo = Join-Path $PSScriptRoot 'hermes-src'
$python = Join-Path $repo 'venv\Scripts\python.exe'
if (!(Test-Path $python)) { throw "Run setup.py prepare first." }
Push-Location $repo
try {
    . .\activate.ps1
    $env:HERMES_DESKTOP_PYTHON = $python
    $env:HERMES_DESKTOP_HERMES_ROOT = $repo
    Set-Location apps\desktop
    pnpm run dev
    if ($LASTEXITCODE -ne 0) { throw "Hermes desktop exited with an error." }
} finally { Pop-Location }
