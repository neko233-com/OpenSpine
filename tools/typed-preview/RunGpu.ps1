param([Parameter(Mandatory=$true)][string]$Compiler)
$ErrorActionPreference='Stop'
$Compiler=(Resolve-Path -LiteralPath $Compiler).Path
$version=(& $Compiler version | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $version -cne 'wang 1.0.11') { throw 'Required Wang 1.0.11 compiler' }
$root=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$original=(Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $PSScriptRoot 'wang.lock')).Hash
$expected='54ff9d0c81d19a1fe1ff465534983e273ad1ac6651e076bd4fb3a748eed933d7'
if ($original.ToLowerInvariant() -ne $expected) { throw 'Reviewed exact lock changed' }
$work=[System.IO.Directory]::CreateTempSubdirectory('openspine-typed-gpu-').FullName
$prior=$env:CWANG
$entered=$false
try {
    $env:CWANG='0'
    New-Item -ItemType Directory -Path (Join-Path $work 'src'),(Join-Path $work 'Fixtures') | Out-Null
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'wang.lock') -Destination $work
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'wang-toolchain.toml') -Destination $work
    $manifest=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'wang.toml')
    if (!$manifest.Contains('entry = "src/Main.wang"')) { throw 'Reviewed entry changed' }
    [System.IO.File]::WriteAllText((Join-Path $work 'wang.toml'),$manifest.Replace('entry = "src/Main.wang"','entry = "src/GpuMain.wang"'))
    foreach ($name in @('Preview.wang','GpuMain.wang')) { Copy-Item -LiteralPath (Join-Path $PSScriptRoot "src/$name") -Destination (Join-Path $work 'src') }
    $fixtures=@(
        @{Source='tests/fixtures/Versions/V23.spx';Name='V23.spx';SHA='76e2a01e90de39e36773d8e4d7185e8af535aabf8a0a83df8de62f238e6bcc42'},
        @{Source='tests/fixtures/Versions/V17.spx';Name='V17.spx';SHA='c87a1c912ed2800adfae6649fb64cfa2d4797a5e445c3aba3f2a6f63e78e7e4b'},
        @{Source='examples/ClockworkBirdRegions.spx';Name='Bird.spx';SHA='b9a7dc1be79940951df87231fdd5f7f8c8a7b96914321aa5ea2e30aedacaf130'})
    foreach ($f in $fixtures) {
        $source=Join-Path $root $f.Source
        if ((Get-FileHash -Algorithm SHA256 -LiteralPath $source).Hash.ToLowerInvariant() -ne $f.SHA) { throw "Reviewed public fixture changed: $($f.Source)" }
        Copy-Item -LiteralPath $source -Destination (Join-Path $work "Fixtures/$($f.Name)")
    }
    Push-Location -LiteralPath $work; $entered=$true
    & $Compiler check . --ownership --error-format json
    if ($LASTEXITCODE -ne 0) { throw 'Strict check failed' }
    & $Compiler build . --target native -o Out
    if ($LASTEXITCODE -ne 0) { throw 'Stock native build failed' }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath 'wang.lock').Hash.ToLowerInvariant() -ne $expected) { throw 'Native build altered exact lock' }
    & (Join-Path $work 'Out/openspine-typed-preview')
    if ($LASTEXITCODE -ne 0) { throw 'Actual GPU probe failed' }
    Write-Output "Compiler SHA256 $((Get-FileHash -Algorithm SHA256 -LiteralPath $Compiler).Hash.ToLowerInvariant())"
    Write-Output "Native SHA256 $((Get-FileHash -Algorithm SHA256 -LiteralPath 'Out/openspine-typed-preview').Hash.ToLowerInvariant())"
} finally {
    if ($entered) { Pop-Location }
    $env:CWANG=$prior
    Remove-Item -Recurse -Force -LiteralPath $work
}
