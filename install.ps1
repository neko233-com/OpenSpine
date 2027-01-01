#requires -Version 5.1
[CmdletBinding()]
param(
    [string]$Msi,
    [string]$Sha256 = '3daec6649451321033d1c93b6aeabe4e7c2ddd4f03de5d44e1a2bc4d52bcec8a',
    [string]$Dir,
    [string]$ManifestSha256 = 'edacb90b8f3e67a8176a5e1e443a0a108a696acd4f100fc7e993a6898119f92f',
    [switch]$Preflight,
    [switch]$Plan
)
$ErrorActionPreference = 'Stop'
$releaseVersion = '0.2.0'
# Mirrors the Wang MSI authoring namespace and fixed GUID nibble profile.
# This is not a package authority: the release version is fixed by this
# script and the existing independently pinned package/manifest digests.
function Get-OpenSpineProductCode([string]$Version) {
    if ($Version -cnotmatch '\A(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,4})\z' -or
        [int]$Matches[1] -gt 255 -or [int]$Matches[2] -gt 255 -or [int]$Matches[3] -gt 65535) {
        throw 'Invalid canonical Windows MSI product version.'
    }
    $algorithm = [Security.Cryptography.SHA256]::Create()
    try {
        $bytes = [Text.Encoding]::UTF8.GetBytes("neko233.openspine.windows-x64/product/$Version")
        $h = [BitConverter]::ToString($algorithm.ComputeHash($bytes)).Replace('-','')
        return ('{{{0}-{1}-8{2}-A{3}-{4}}}' -f $h.Substring(0,8),$h.Substring(8,4),
            $h.Substring(13,3),$h.Substring(17,3),$h.Substring(20,12))
    } finally { $algorithm.Dispose() }
}
$productCode = Get-OpenSpineProductCode $releaseVersion
function Get-OpenSpinePath([string[]]$Drives) {
    # An inaccessible or full D drive is an error, never a reason to retry on C.
    if ($Drives -contains 'D:\') { return 'D:\IDE\OpenSpine' }
    return 'C:\IDE\OpenSpine'
}
if ($env:OS -ne 'Windows_NT') { throw 'Use sh ./install.sh for the Apple ARM64 DMG.' }
if (!$Dir) { $Dir = Get-OpenSpinePath ([Environment]::GetLogicalDrives()) }
if ($Dir -notmatch '^[A-Za-z]:[\\/]' -or $Dir.Substring(2) -match '[\x00-\x1f:"*?<>|]') { throw 'Use an absolute drive path.' }
$target = [IO.Path]::GetFullPath($Dir).TrimEnd('\','/')
if ($target.Length -le 3) { throw 'Refusing a drive root.' }
if ($Plan) { Write-Output $target; return }
if (!$Msi) {
    $name = "OpenSpine-$releaseVersion-windows-x64.msi"
    $Msi = Join-Path $PSScriptRoot $name
    if (!(Test-Path -LiteralPath $Msi)) { $Msi = Join-Path $PSScriptRoot "build/stock-mac/windows-msi/$name" }
}
$file = Get-Item -LiteralPath $Msi -Force
if ($file.PSIsContainer -or $file.Extension -ne '.msi' -or ($file.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    throw 'Expected the regular Windows x64 MSI.'
}
if ($Sha256 -notmatch '^[0-9a-f]{64}$' -or (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash -ne $Sha256) {
    throw 'Unrecognized MSI. Check the independent package SHA256.'
}
$cursor = [IO.Path]::GetDirectoryName($target)
while ($cursor) {
    if (Test-Path -LiteralPath $cursor) {
        $item = Get-Item -Force -LiteralPath $cursor
        if (!$item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw "Refusing a non-directory or reparse point at $cursor"
        }
    }
    $cursor = [IO.Path]::GetDirectoryName($cursor)
}
# Only a matching registered product at its original path may be a no-op.
# Reconstruct the canonical manifest from the 16 fixed, bounded files.
function Test-OpenSpinePayload([string]$Directory,[string]$Version,[string]$Digest) {
    $members = @(
    'docs/AgentGuide.md'
    'docs/SPX.md'
    'docs/StockDesktop.md'
    'docs/WindowsDistribution.md'
    'examples/ClockworkBird.spx'
    'examples/ClockworkBirdMesh.spx'
    'examples/ClockworkBirdMeshPreview.spx'
    'examples/ClockworkBirdRegions.spx'
    'fonts/NotoSansSC-Regular.ttf'
    'fonts/OFL-NotoSansSC.txt'
    'icons/openspine.ico'
    'LICENSE'
    'openspine.exe'
    'profiles/StockWindows.json'
    'README-CN.md'
    'README.md'
    )
    $rows = @('wang-pc-installer-manifest/1','neko233.openspine',$Version,'windows-x64','user','AOT','openspine.exe','','','16')
    foreach ($name in $members) {
        $path = Join-Path $Directory $name
        $parent = Get-Item -Force -LiteralPath (Split-Path -Parent $path)
        if ($parent.Attributes -band [IO.FileAttributes]::ReparsePoint) { return $false }
        $item = Get-Item -Force -LiteralPath $path
        if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
            $item.Length -lt 1 -or $item.Length -gt 16777216) { return $false }
        $hash = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
        $rows += "$name`t$($item.Length)`t$hash"
    }
    $algorithm = [Security.Cryptography.SHA256]::Create()
    try {
        $bytes = [Text.Encoding]::UTF8.GetBytes(($rows -join "`n") + "`n")
        $actual = [BitConverter]::ToString($algorithm.ComputeHash($bytes)).Replace('-','')
        return $actual -eq $Digest
    } finally { $algorithm.Dispose() }
}
$location = 'HKCU:\Software\neko233-com\OpenSpine\Msi'
$engine = New-Object -ComObject WindowsInstaller.Installer
$state = $engine.GetType().InvokeMember('ProductState','GetProperty',$null,$engine,@($productCode))
if (Test-Path -LiteralPath $target) {
    $folder = Get-Item -Force -LiteralPath $target
    if ($PSBoundParameters.ContainsKey('Sha256') -and !$PSBoundParameters.ContainsKey('ManifestSha256')) {
        throw 'Destination already exists. An explicit MSI digest requires its matching manifest digest to verify an existing installation.'
    }
    if (!$Preflight -and $state -eq 5 -and $folder.PSIsContainer -and !($folder.Attributes -band [IO.FileAttributes]::ReparsePoint) -and
        (Test-Path -LiteralPath $location) -and (Get-ItemPropertyValue -LiteralPath $location -Name InstallDir).TrimEnd('\') -eq $target -and
        (Test-OpenSpinePayload $target $releaseVersion $ManifestSha256)) {
        Write-Output "OpenSpine already current at $target"
        return
    }
    throw "Destination already exists. Nothing replaced at $target"
}
if ($state -ne -1 -or (Test-Path -LiteralPath $location)) { throw 'Existing OpenSpine registration left untouched.' }
if ($Preflight) { Write-Output $target; return }
$previous = $env:CWANG
$env:CWANG = '0'
$log = [IO.Path]::GetTempFileName()
try {
    $arguments = '/i "{0}" /qn /norestart INSTALLDIR="{1}" /L*v "{2}"' -f $file.FullName,$target,$log
    $result = Start-Process -FilePath "$env:SystemRoot\System32\msiexec.exe" -ArgumentList $arguments -PassThru -Wait
    if ($result.ExitCode -notin 0,3010) {
        Select-String -LiteralPath $log -Pattern 'Return value 3|Error [0-9]{4}|Note: 1: 2[0-9]{3}' -Context 4,1 |
            Select-Object -Last 12 | ForEach-Object { Write-Warning $_.ToString() }
        throw "Windows Installer failed ($($result.ExitCode)) at $target" }
    if ($result.ExitCode -eq 3010) { Write-Warning 'Windows Installer reports a pending restart. No restart was requested.' }
    if (!(Test-Path -LiteralPath "$target\openspine.exe" -PathType Leaf)) { throw 'Expected application missing after installation.' }
    Write-Output "Installed OpenSpine at $target\openspine.exe"
} finally { $env:CWANG = $previous; Remove-Item -LiteralPath $log -ErrorAction SilentlyContinue }
