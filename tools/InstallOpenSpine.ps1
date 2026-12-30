#requires -Version 7.0
param(
    [string]$Setup = "",
    [string]$Dir = ""
)
# Idempotent per-user install of the latest OpenSpine setup built in this repo.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
if (-not $Setup) {
    $Setup = Get-ChildItem -LiteralPath (Join-Path $root "dist") -Filter "OpenSpine-*-setup.exe" |
        Where-Object { $_.Name -match '^OpenSpine-\d+\.\d+\.\d+-setup\.exe$' } |
        Sort-Object { [version]($_.BaseName -replace '^OpenSpine-|\-setup$','') } -Descending |
        Select-Object -First 1 -ExpandProperty FullName
}
if (-not $Setup -or -not (Test-Path -LiteralPath $Setup)) { throw "OpenSpine setup not found; run PackageWindows.wang first." }
$inspect = & $Setup inspect
if ($LASTEXITCODE -ne 0) { throw "setup inspect failed" }
$version = ($inspect | Select-String -Pattern '^version=' | Select-Object -First 1).Line -replace '^version=', ''
if ($inspect -notcontains 'product=neko233.openspine' -or $inspect -notcontains 'exe=openspine.exe') {
    throw "Unexpected installer product"
}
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
if ($LASTEXITCODE -ne 0 -or $prod -notmatch '^production-check\s+true\s+checks=4\b') { throw "installed production-check failed" }
if (-not (Test-Path -LiteralPath (Join-Path $installDir "icons\openspine.ico"))) { throw "installed icon missing" }
if ([version]$version -ge [version]'0.2.0') {
    $pin = Get-Content -LiteralPath (Join-Path $root 'profiles/StockWindows.json') -Raw | ConvertFrom-Json
    foreach ($asset in @(
        @('fonts/NotoSansSC-Regular.ttf',$pin.font),
        @('fonts/OFL-NotoSansSC.txt',$pin.license),
        @('icons/openspine.ico',$pin.icon)
    )) {
        if ((Get-FileHash -LiteralPath (Join-Path $installDir $asset[0])).Hash -ne $asset[1]) {
            throw "Installed asset verification failed for $($asset[0])"
        }
    }
}
Write-Output "OpenSpine $version installed idempotently at $installDir"
Write-Output "unified exe serves editor + CLI + MCP stdio; icon present; validation and production checks passed"
