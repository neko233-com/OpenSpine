$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$out = Join-Path $PSScriptRoot 'Fixtures'
$fixtures = @(
    @{ Source='tests/fixtures/Versions/V23.spx'; Name='V23.spx'; SHA='76e2a01e90de39e36773d8e4d7185e8af535aabf8a0a83df8de62f238e6bcc42' },
    @{ Source='tests/fixtures/Versions/V17.spx'; Name='V17.spx'; SHA='c87a1c912ed2800adfae6649fb64cfa2d4797a5e445c3aba3f2a6f63e78e7e4b' },
    @{ Source='examples/ClockworkBirdRegions.spx'; Name='Bird.spx'; SHA='b9a7dc1be79940951df87231fdd5f7f8c8a7b96914321aa5ea2e30aedacaf130' }
)
foreach ($f in $fixtures) {
    $path = Join-Path $root $f.Source
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash.ToLowerInvariant() -ne $f.SHA) { throw "Reviewed public fixture changed: $($f.Source)" }
}
New-Item -ItemType Directory -Force -Path $out | Out-Null
foreach ($f in $fixtures) {
    $destination = Join-Path $out $f.Name
    if (Test-Path -LiteralPath $destination) {
        if ((Get-FileHash -Algorithm SHA256 -LiteralPath $destination).Hash.ToLowerInvariant() -ne $f.SHA) { throw "Refuse replacing unrelated fixture $destination" }
    } else { Copy-Item -LiteralPath (Join-Path $root $f.Source) -Destination $destination }
}
