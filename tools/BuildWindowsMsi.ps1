#requires -Version 7.0
# Host orchestration only. The Wang author writes the entire database and CAB.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Compiler,
    [Parameter(Mandatory)][string]$CompilerSha256,
    [Parameter(Mandatory)][string]$Executable,
    [Parameter(Mandatory)][string]$ExecutableSha256,
    [Parameter(Mandatory)][string]$AssetDirectory,
    [Parameter(Mandatory)][string]$NewDirectory,
    [string]$InstallerSource,
    [switch]$InstallExact
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$Compiler = (Resolve-Path -LiteralPath $Compiler).Path
function Get-LocalInput([string]$Path) {
    $rel = [IO.Path]::GetRelativePath($root,(Resolve-Path -LiteralPath $Path).Path).Replace('\','/')
    if ([IO.Path]::IsPathRooted($rel) -or $rel -match '(^|/)\.\.(/|$)|[\r\n\t]') { throw 'Use a repository-local input.' }
    $rel
}
if (!$InstallerSource) { $InstallerSource = Join-Path $root '../wang-pc-installer' }
$cab = (Resolve-Path -LiteralPath "$InstallerSource/msi/src/Cabinet.wang").Path
$exe = Get-LocalInput $Executable
$assets = Get-LocalInput $AssetDirectory
$dest = [IO.Path]::GetFullPath($NewDirectory)
if ([IO.Path]::GetRelativePath($root,$dest).Replace('\','/') -notmatch '^build/[^/]' -or (Test-Path -LiteralPath $dest)) {
    throw 'Select a new directory under build/.'
}
if ($IsMacOS -and $CompilerSha256 -ne 'd99d7a0664460c2260b47bd28f0dc7b06dec147e7f0ba47c56256e5129016daa') {
    throw 'Unexpected Apple ARM64 compiler SHA256.'
}
$previous = $env:CWANG
$env:CWANG = '0'
$work = "build/msi-$([guid]::NewGuid().ToString('N'))"
Push-Location $root
try {
    $lock = (Get-FileHash 'tools/installer/wang.lock').Hash
    [void][IO.Directory]::CreateDirectory("$root/$work/out")
    & "$PSScriptRoot/PlanWindows.ps1" -Compiler $Compiler -CompilerSha256 $CompilerSha256 `
        -Executable "$root/$exe" -ExecutableSha256 $ExecutableSha256 -AssetDirectory "$root/$assets" `
        -NewDirectory "$root/$work/plan" -InstallExact:$InstallExact
    # Pin the standalone CAB profile separately from the published v3
    # Installer and Dmg packages. No user paths enter the published files.
    [void][IO.Directory]::CreateDirectory("$root/$work/author/src")
    Copy-Item -LiteralPath 'tools/installer/wang.toml','tools/installer/wang.lock' -Destination "$work/author"
    Copy-Item -LiteralPath 'tools/installer/src/Main.wang','tools/installer/src/Image.wang','tools/installer/src/MacSeal.wang',`
        'tools/installer/src/Compound.wang','tools/installer/src/MsiDatabase.wang',`
        'tools/installer/integration/Msi.wang','tools/installer/integration/MsiAdmission.test.wang',$cab -Destination "$work/author/src"
    if ((Get-FileHash -LiteralPath "$work/author/src/Cabinet.wang").Hash -ne '2aa186fa20add941b229d2ae9a635c84ddf802612a2713a0b75713e0b1a308e3') {
        throw 'Expected the Cabinet module from wang-pc-installer 4b1646dbd29368c36bea50dfe05880e86f039734.'
    }
    Push-Location "$work/author"
    try {
        & $Compiler check src/Msi.wang
        if ($LASTEXITCODE) { throw 'MSI ownership check failed.' }
        & $Compiler test src/MsiAdmission.test.wang --strict -j 1
        if ($LASTEXITCODE) { throw 'MSI manifest admission failed.' }
        & $Compiler build-bin src/Msi.wang --no-plugins -o "$root/$work/bin"
        if ($LASTEXITCODE) { throw 'Wang MSI authoring build failed.' }
    } finally { Pop-Location }
    if ((Get-FileHash 'tools/installer/wang.lock').Hash -ne $lock -or (Get-FileHash "$work/author/wang.lock").Hash -ne $lock) { throw 'Packaging lock drift.' }
    $writer = if ($IsWindows) { "$work/bin/openspine-package.exe" } else { "$work/bin/openspine-package" }
    $manifest = "$work/plan/OpenSpine.manifest"
    $version = (Get-Content -LiteralPath $manifest)[2]
    $name = "OpenSpine-$version-windows-x64.msi"
    $output = "$work/out/$name"
    & $writer $manifest (Get-FileHash -LiteralPath $manifest).Hash.ToLowerInvariant() $exe $assets $output
    if ($LASTEXITCODE) { throw 'MSI generation or readback failed.' }
    $digest = (Get-FileHash -LiteralPath $output).Hash.ToLowerInvariant()
    Copy-Item -LiteralPath $manifest -Destination "$work/out"
    [IO.File]::WriteAllText("$root/$output.sha256","$digest  $name`n")
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dest))
    [IO.Directory]::Move("$root/$work/out",$dest)
    '{0} {1:N2} MB SHA256 {2}' -f "$dest/$name",((Get-Item -LiteralPath "$dest/$name").Length / 1000000),$digest
} finally {
    if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse }
    Pop-Location
    $env:CWANG = $previous
}
