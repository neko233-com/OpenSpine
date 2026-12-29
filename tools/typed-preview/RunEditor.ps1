param(
    [Parameter(Mandatory=$true)][string]$Compiler,
    [Parameter(Mandatory=$true)][string]$Font,
    [string]$ReceiptDirectory
)
$ErrorActionPreference = 'Stop'
$Compiler = (Resolve-Path -LiteralPath $Compiler).Path
$Font = (Resolve-Path -LiteralPath $Font).Path
$profile = Join-Path $PSScriptRoot 'profiles/Editor'
$lockSha = '36f7431eac560e8319da13e3aaf96b4b64d98c401e84d82d2fd89133ec2b11be'
$fontSha = 'd45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16'
$fixtureSha = 'aed6044da58cb487dbacd32b3365a2fb94c152289676d70cd685861850e31e96'
function Sha([string]$Path) { (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant() }
if ((Sha (Join-Path $profile 'wang.lock')) -ne $lockSha) { throw 'Exact Editor profile lock changed' }
if ((Sha $Font) -ne $fontSha) { throw 'Use the exact existing licensed NotoSansSC-Regular.ttf' }
if ((Sha (Join-Path $profile 'fixtures/TypedEditor.spx')) -ne $fixtureSha) { throw 'Synthetic SPX fixture changed' }
if ($ReceiptDirectory) {
    $ReceiptDirectory = [System.IO.Path]::GetFullPath($ReceiptDirectory)
    if (Test-Path -LiteralPath $ReceiptDirectory) { throw 'Receipts destination must be new' }
}
$work = [System.IO.Directory]::CreateTempSubdirectory('openspine-typed-editor-').FullName
$prior = $env:CWANG
$entered = $false
try {
    $env:CWANG = '0'
    New-Item -ItemType Directory -Path (Join-Path $work 'src'),(Join-Path $work 'Fixtures'),(Join-Path $work 'Fonts') | Out-Null
    Copy-Item -LiteralPath (Join-Path $profile 'wang.toml'),(Join-Path $profile 'wang.lock') -Destination $work
    foreach ($name in @('Preview.wang','EditorSession.wang','EditorRender.wang','EditorMain.wang')) {
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot "src/$name") -Destination (Join-Path $work 'src')
    }
    Copy-Item -LiteralPath (Join-Path $profile 'fixtures/TypedEditor.spx') -Destination (Join-Path $work 'Fixtures')
    [System.IO.File]::Copy($Font,(Join-Path $work 'Fonts/NotoSansSC-Regular.ttf'),$false)
    Push-Location -LiteralPath $work; $entered = $true
    # Exact installed v3 graph is required; do not update or bypass resolver.
    & $Compiler check .
    if ($LASTEXITCODE -ne 0) { throw 'Editor strict check failed; install the exact profile pins' }
    & $Compiler build . --target native --no-plugins -o Out
    if ($LASTEXITCODE -ne 0) { throw 'Stock0 native Editor fixture build failed' }
    if ((Sha 'wang.lock') -ne $lockSha) { throw 'Native build altered exact profile lock' }
    $binary = 'Out/openspine-typed-editor'
    if ($IsWindows) { $binary += '.exe' }
    & (Join-Path $work $binary)
    if ($LASTEXITCODE -ne 0) { throw 'Editor native fixture failed' }
    if ((Sha 'Fixtures/TypedEditor.spx') -ne $fixtureSha) { throw 'Input fixture mutated' }
    $compiled = Sha $Compiler
    Write-Output "Compiler SHA256 $compiled"
    Write-Output "Native SHA256 $(Sha $binary)"
    $golden = @{
        'Before.rgba' = 'e770fadd704add4772cb12ab8c574c66f0a432b718f42708a45ed2d96e9b2e6b'
        'Draft.rgba' = '5640abb4b7722ce8e159bac5fbb32c8a0cbf0768ac4260ceb99efbf94c82d7b1'
        'After.rgba' = '96b33dd6d8cd04f7ac3889f4fc7ac22e817631be667a3617530ca9a5bc199948'
        'Renamed.spx' = 'c23b134d1858ba15113e94cbff1f3279b09dc18d5c9bc96d3902952092cd9c2f'
    }
    foreach ($name in @('Before.rgba','Draft.rgba','After.rgba','Renamed.spx')) {
        $hash = Sha $name
        if ($compiled -eq 'b0b70e536c15cfb93a9718e68f0fd65470ee0edc696f9b744ae5f0246e9d0c5e' -and $hash -ne $golden[$name]) { throw "Exact reviewed artifact differs: $name" }
        Write-Output "$name SHA256 $hash"
    }
    if ($ReceiptDirectory) {
        New-Item -ItemType Directory -Path $ReceiptDirectory | Out-Null
        foreach ($name in @('Before.rgba','Draft.rgba','After.rgba','Renamed.spx')) {
            [System.IO.File]::Copy((Join-Path $work $name),(Join-Path $ReceiptDirectory $name),$false)
        }
    }
} finally {
    if ($entered) { Pop-Location }
    $env:CWANG = $prior
    Remove-Item -Recurse -Force -LiteralPath $work
}
