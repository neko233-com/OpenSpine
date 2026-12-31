#requires -Version 7.0
# Generate a reviewed user-scope manifest, empty-target dry run and local setup recipe.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Compiler,
    [Parameter(Mandatory)][string]$CompilerSha256,
    [Parameter(Mandatory)][string]$Executable,
    [Parameter(Mandatory)][string]$ExecutableSha256,
    [Parameter(Mandatory)][string]$AssetDirectory,
    [Parameter(Mandatory)][string]$NewDirectory,
    [switch]$InstallExact
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$Compiler = (Resolve-Path -LiteralPath $Compiler).Path
if ($CompilerSha256 -notmatch '^[0-9a-f]{64}$' -or (Get-FileHash -LiteralPath $Compiler).Hash -ne $CompilerSha256) {
    throw 'Expected the independently verified compiler SHA256.'
}
function Get-ProjectPath([string]$Path) {
    $rel = [IO.Path]::GetRelativePath($root,[IO.Path]::GetFullPath($Path)).Replace('\','/')
    if ([IO.Path]::IsPathRooted($rel) -or $rel -match '(^|/)\.\.(/|$)|[\r\n\t]') { throw 'Use a repository-local stage.' }
    return $rel
}
$exe = Get-ProjectPath $Executable
$assets = Get-ProjectPath $AssetDirectory
$out = Get-ProjectPath $NewDirectory
$previous = $env:CWANG
$env:CWANG = '0'
Push-Location $root
try {
    if ((& $Compiler --version) -ne 'wang 1.1.0') { throw 'Compiler version mismatch' }
    if (Test-Path -LiteralPath $out) { throw 'Plan directory must be new.' }
    $version = (Select-String -LiteralPath 'wang.toml' -Pattern '^version = "(\d+\.\d+\.\d+)"$').Matches[0].Groups[1].Value
    $locked = (Get-FileHash 'tools/installer/wang.lock').Hash
    $get = @('get','tools/installer')
    if ($InstallExact) {
        $rev = '2a8a66465a1f706ecc8fd654d2326489ab5f979c'
        $get += @('--reachable','--install','Installer','--commit',$rev,'--install','Dmg','--commit',$rev)
    }
    $packages = & $Compiler @get
    if ($LASTEXITCODE) { throw 'Installer dependency acquisition failed' }
    $formats = @($packages | ForEach-Object {
        $candidate = Join-Path $_.Trim() 'setup/src/Format.wang'
        if (Test-Path -LiteralPath $candidate -PathType Leaf) { $candidate }
    })
    if ($formats.Count -ne 1) { throw 'Expected the pinned installer recipe parser.' }
    if ((Get-FileHash 'tools/installer/wang.lock').Hash -ne $locked) { throw 'Installer lock changed.' }
    $bin = "build/installer-tool-$([guid]::NewGuid().ToString('N'))"
    try {
        & $Compiler build-bin tools/installer --mode server --no-plugins -o $bin
        if ($LASTEXITCODE) { throw 'Installer tool build failed.' }
        $tool = if ($IsWindows) { "$bin/openspine-package.exe" } else { "$bin/openspine-package" }
        & $tool windows-x64 $version $exe $ExecutableSha256.ToLowerInvariant() $assets $out
        if ($LASTEXITCODE) { throw 'Windows packaging preflight failed.' }
        # The pure format parser is a sibling of the engine entry, not exported by Installer.
        Copy-Item -LiteralPath $formats[0] -Destination "$bin/Format.wang"
        if ((Get-FileHash "$bin/Format.wang").Hash -ne '341ffcab149e73d3aee27076a7bff6dbfe543cf6c74e7da4d4dfa2709deef851') {
            throw 'Unexpected recipe parser digest.'
        }
        Copy-Item -LiteralPath 'tools/installer/integration/RecipeProbe.wang' -Destination $bin
        & $Compiler run "$bin/RecipeProbe.wang" -- "$out/OpenSpine.recipe"
        if ($LASTEXITCODE) { throw 'Pinned setup parser rejected the local recipe.' }
        if ((Get-FileHash 'tools/installer/wang.lock').Hash -ne $locked) { throw 'Installer lock changed.' }
    } finally {
        if (Test-Path -LiteralPath $bin) { Remove-Item -LiteralPath $bin -Recurse }
    }
} finally {
    Pop-Location
    $env:CWANG = $previous
}
