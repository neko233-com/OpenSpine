#requires -Version 5.1
[CmdletBinding()]
param(
    [string]$Msi,
    [string]$Sha256 = 'c0683c95797c526a2ff554e4080acca3ede660ec55100c488f01588d27cf6504',
    [string]$Dir,
    [switch]$Preflight,
    [switch]$Plan
)
$ErrorActionPreference = 'Stop'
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
    $name = 'OpenSpine-0.2.0-windows-x64.msi'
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
if (Test-Path -LiteralPath $target) { throw "Destination already exists. Nothing replaced at $target" }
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
