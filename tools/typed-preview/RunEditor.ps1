param(
    [Parameter(Mandatory=$true)][string]$Compiler,
    [Parameter(Mandatory=$true)][string]$Font,
    [string]$ReceiptDirectory,
    [switch]$Animation,
    [switch]$InstallExact
)
$ErrorActionPreference = 'Stop'
$Compiler = (Resolve-Path -LiteralPath $Compiler).Path
$Font = (Resolve-Path -LiteralPath $Font).Path
$profile = Join-Path $PSScriptRoot 'profiles/Editor'
$lockSha = '36f7431eac560e8319da13e3aaf96b4b64d98c401e84d82d2fd89133ec2b11be'
$fontSha = 'd45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16'
$fixtureName = 'TypedEditor.spx'
$fixtureSha = 'aed6044da58cb487dbacd32b3365a2fb94c152289676d70cd685861850e31e96'
if ($Animation) { $fixtureName = 'TypedAnimation.spx'; $fixtureSha = '177585530ef5f614d6a5ca480e85fa88ca18bc7b44eeb744e4a9ec74fe124eb8' }
function Sha([string]$Path) { (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant() }
if ((Sha (Join-Path $profile 'wang.lock')) -ne $lockSha) { throw 'Exact Editor profile lock changed' }
if ((Sha $Font) -ne $fontSha) { throw 'Use the exact existing licensed NotoSansSC-Regular.ttf' }
if ((Sha (Join-Path $profile "fixtures/$fixtureName")) -ne $fixtureSha) { throw 'Synthetic SPX fixture changed' }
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
    Copy-Item -LiteralPath (Join-Path $profile 'wang.lock') -Destination $work
    $manifest = Get-Content -Raw -LiteralPath (Join-Path $profile 'wang.toml')
    if ($Animation) { $manifest = $manifest.Replace('entry = "src/EditorMain.wang"','entry = "src/EditorAnimationMain.wang"') }
    [System.IO.File]::WriteAllText((Join-Path $work 'wang.toml'),$manifest)
    foreach ($name in @('Preview.wang','EditorSession.wang','KeyTimeline.wang','EditorRender.wang','EditorProof.wang','EditorAssets.wang','EditorProject.wang','EditorMain.wang','EditorAnimationMain.wang')) {
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot "src/$name") -Destination (Join-Path $work 'src')
    }
    Copy-Item -LiteralPath (Join-Path $profile "fixtures/$fixtureName") -Destination (Join-Path $work 'Fixtures')
    [System.IO.File]::Copy($Font,(Join-Path $work 'Fonts/NotoSansSC-Regular.ttf'),$false)
    Push-Location -LiteralPath $work; $entered = $true
    # Optional first install uses the exact existing graph, never update.
    if ($InstallExact) {
        $g = '4db1dab82b0002c307ce73fc48542eb6dc5fd077'
        $r = '27c8cab671beb798fdf6a8b4e0ab937b9172baa3'
        & $Compiler get . --install rig --commit $r --install paint --commit $g --install input --commit $g --install presentation --commit $g --install font --commit $g --install atlas --commit $g --reachable
        if ($LASTEXITCODE -ne 0 -or (Sha 'wang.lock') -ne $lockSha) { throw 'Exact typed dependency install failed or changed the lock' }
    }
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
    if ((Sha "Fixtures/$fixtureName") -ne $fixtureSha) { throw 'Input fixture mutated' }
    $compiled = Sha $Compiler
    Write-Output "Compiler SHA256 $compiled"
    Write-Output "Native SHA256 $(Sha $binary)"
    $golden = @{
        'Before.rgba' = 'e770fadd704add4772cb12ab8c574c66f0a432b718f42708a45ed2d96e9b2e6b'
        'Draft.rgba' = '5640abb4b7722ce8e159bac5fbb32c8a0cbf0768ac4260ceb99efbf94c82d7b1'
        'After.rgba' = '96b33dd6d8cd04f7ac3889f4fc7ac22e817631be667a3617530ca9a5bc199948'
        'Renamed.spx' = 'c23b134d1858ba15113e94cbff1f3279b09dc18d5c9bc96d3902952092cd9c2f'
    }
    $receiptNames = @('Before.rgba','Draft.rgba','After.rgba','Renamed.spx')
    if ($Animation) {
        $receiptNames = @('AnimationStart.rgba','AnimationMid.rgba','AnimationEnd.rgba','AnimationLoop.rgba','AnimationOther.rgba')
        $golden = @{
            'AnimationStart.rgba' = '5c8a4d7d2ff27a987ac549a78e40fbb7766807727b5adda5d6896b817d4279de'
            'AnimationMid.rgba' = '6904a3dcc6c2e80ed2095dcd169ca6eea5a8f4213ee6895c03ef9ecf8f40335d'
            'AnimationEnd.rgba' = '2b410a023c82c5c0081396ce4c831faca7e848ee7c3482337f56720ab8a49a7f'
            'AnimationLoop.rgba' = '5f67c471916011302bb11c32e82ab0537dda4d774ba5ef0053d7ee83052cd64c'
            'AnimationOther.rgba' = 'ed4e94c21290066ec5f151ff8fdb5c16ad780fdf658c175c8dcbfabb5ba7fde8'
        }
    }
    foreach ($name in $receiptNames) {
        $hash = Sha $name
        if ($compiled -eq 'b0b70e536c15cfb93a9718e68f0fd65470ee0edc696f9b744ae5f0246e9d0c5e' -and $hash -ne $golden[$name]) { throw "Exact reviewed artifact differs: $name" }
        Write-Output "$name SHA256 $hash"
    }
    if ($ReceiptDirectory) {
        New-Item -ItemType Directory -Path $ReceiptDirectory | Out-Null
        foreach ($name in $receiptNames) {
            [System.IO.File]::Copy((Join-Path $work $name),(Join-Path $ReceiptDirectory $name),$false)
        }
    }
} finally {
    if ($entered) { Pop-Location }
    $env:CWANG = $prior
    Remove-Item -Recurse -Force -LiteralPath $work
}
