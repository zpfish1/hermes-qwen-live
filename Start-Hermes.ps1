param([switch]$Packaged)
$ErrorActionPreference = "Stop"
$repo = Join-Path $PSScriptRoot 'hermes-src'
$python = Join-Path $repo 'venv\Scripts\python.exe'
if (!(Test-Path $python)) { throw "Run setup.py prepare first." }
$localTools = Join-Path $PSScriptRoot 'windows.json'
$oldPath = $env:PATH
$vars = @('HERMES_HOME','HERMES_DESKTOP_PYTHON','HERMES_DESKTOP_HERMES_ROOT',
    'HERMES_DESKTOP_SKIP_PROTOCOL_REGISTRATION','HERMES_DESKTOP_USER_DATA_DIR','PYTHONUTF8',
    'HERMES_DESKTOP_CDP_PORT')
$original = @{}
foreach ($name in $vars) { $original[$name] = [Environment]::GetEnvironmentVariable($name) }
Push-Location $repo
try {
    if (Test-Path -LiteralPath $localTools) {
        # Local path overrides let a packaged Windows install supply the pinned
        # tools without running the upstream installer against the active profile.
        $settings = Get-Content -LiteralPath $localTools -Raw -Encoding UTF8 | ConvertFrom-Json
        foreach ($binary in @($settings.node, $settings.pnpm, $settings.git)) {
            if (!(Test-Path -LiteralPath $binary -PathType Leaf)) { throw "Missing local tool: $binary" }
        }
        $env:PATH = ((@($settings.node,$settings.pnpm,$settings.git) | ForEach-Object { Split-Path -Parent $_ }) -join ';') + ';' + $oldPath
        $env:HERMES_HOME = $settings.home
        $env:HERMES_DESKTOP_USER_DATA_DIR = Join-Path $env:LOCALAPPDATA 'Hermes-QwenLive\desktop'
        $pnpmCommand = $settings.pnpm
    } elseif (!$Packaged) {
        # A packaged launch already has its desktop files and pinned Python.
        # Only bootstrap upstream tools for a development launch that needs them.
        if (!(Get-Command pnpm -ErrorAction SilentlyContinue) -or !(Get-Command node -ErrorAction SilentlyContinue)) {
            . .\activate.ps1
        }
        $pnpmCommand = 'pnpm'
    }
    $env:PYTHONUTF8 = '1'
    $env:HERMES_DESKTOP_CDP_PORT = 'off'
    $env:HERMES_DESKTOP_SKIP_PROTOCOL_REGISTRATION = '1'
    $env:HERMES_DESKTOP_PYTHON = $python
    $env:HERMES_DESKTOP_HERMES_ROOT = $repo
    Set-Location apps\desktop
    if ($Packaged) {
        $app = Join-Path $repo 'apps\desktop\release\win-unpacked\Hermes.exe'
        if (!(Test-Path -LiteralPath $app -PathType Leaf)) { throw 'Run pnpm run pack in apps\desktop first.' }
        if (!(Test-Path -LiteralPath (Join-Path $repo 'speech\voice\qwen_live.py'))) { throw 'Qwen Live patch missing.' }
        if (!$env:HERMES_HOME) { $env:HERMES_HOME = Join-Path $env:LOCALAPPDATA 'hermes' }
        $env:HERMES_DESKTOP_USER_DATA_DIR = Join-Path $env:LOCALAPPDATA 'Hermes-QwenLive\desktop'
        $process = Start-Process -FilePath $app -WorkingDirectory (Split-Path -Parent $app) -WindowStyle Normal -PassThru
        Write-Output "Hermes Qwen Live started, PID $($process.Id)"
    } else {
        & $pnpmCommand run dev
        if ($LASTEXITCODE -ne 0) { throw "Hermes desktop exited with an error." }
    }
} finally {
    Pop-Location
    if (Test-Path -LiteralPath $localTools) { $env:PATH = $oldPath }
    foreach ($name in $vars) { [Environment]::SetEnvironmentVariable($name, $original[$name], 'Process') }
}
