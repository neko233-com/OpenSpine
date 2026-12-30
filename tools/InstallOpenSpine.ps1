#requires -Version 5.1
param(
    [string]$Setup = "",
    [string]$Dir = ""
)
# Idempotent per-user install of the latest OpenSpine setup built in this repo.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
if (-not $Setup) {
    $Setup = Get-ChildItem -LiteralPath (Join-Path $root "dist") -Filter "OpenSpine-*-setup.exe" |
        Sort-Object Name -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $Setup -or -not (Test-Path -LiteralPath $Setup)) { throw "OpenSpine setup not found; run PackageWindows.wang first." }
$inspect = & $Setup inspect
if ($LASTEXITCODE -ne 0) { throw "setup inspect failed" }
$version = ($inspect | Select-String -Pattern '^version=' | Select-Object -First 1).Line -replace '^version=', ''
$argsList = @("install", "--silent", "--no-launch")
if ($Dir) { $argsList += @("--dir", $Dir) }
& $Setup @argsList
if ($LASTEXITCODE -ne 0) { throw "OpenSpine install failed with exit code $LASTEXITCODE" }
$installDir = if ($Dir) { $Dir } else { Join-Path $env:LOCALAPPDATA "Programs\OpenSpine" }
$exe = Join-Path $installDir "openspine.exe"
if (-not (Test-Path -LiteralPath $exe)) { throw "installed executable missing: $exe" }
$sample = Join-Path $installDir "examples\ClockworkBird.spx"
$cli = & $exe validate $sample
if ($LASTEXITCODE -ne 0 -or ($cli -notmatch '^valid')) { throw "installed unified CLI validation failed: $cli" }
$prod = & $exe production-check
if ($LASTEXITCODE -ne 0) { throw "installed production-check failed" }
if (-not (Test-Path -LiteralPath (Join-Path $installDir "icons\openspine.ico"))) { throw "installed icon missing" }
Write-Output "OpenSpine $version installed idempotently at $installDir"
Write-Output "unified exe serves editor + CLI + MCP stdio; icon present; validation and production checks passed"