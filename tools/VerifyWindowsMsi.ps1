#requires -Version 7.0
# Manual mode is exclusively for an isolated, disposable Windows x64 test
# machine. Use the reviewed pair from this checkout or explicitly supply both.
[CmdletBinding()]
param(
    [switch]$IsolatedTestMachine,
    [switch]$PreflightOnly,
    [string]$ReceiptPath,
    [string]$PackageDirectory,
    [string]$ExpectedMsi,
    [string]$ExpectedManifest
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
if (!$IsWindows -or $env:CWANG -ne '0' -or [Runtime.InteropServices.RuntimeInformation]::OSArchitecture -ne 'X64') {
    throw 'Requires Windows x64 and CWANG=0.'
}
$root = Split-Path -Parent $PSScriptRoot
if ($PreflightOnly -and $ReceiptPath) { throw 'Preflight cannot issue an installation receipt.' }
if ($ReceiptPath) {
    $ReceiptPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($ReceiptPath)
    if ((Test-Path -LiteralPath $ReceiptPath) -or !(Test-Path -LiteralPath (Split-Path $ReceiptPath) -PathType Container)) {
        throw 'Use a new receipt path inside an existing directory.'
    }
}
if ($IsolatedTestMachine) {
    if (!$ExpectedMsi -and !$ExpectedManifest) {
        $ExpectedMsi = '3daec6649451321033d1c93b6aeabe4e7c2ddd4f03de5d44e1a2bc4d52bcec8a'
        $ExpectedManifest = 'edacb90b8f3e67a8176a5e1e443a0a108a696acd4f100fc7e993a6898119f92f'
    }
    if ($env:CI -or !$PackageDirectory -or $ExpectedMsi -notmatch '^[a-fA-F0-9]{64}$' -or $ExpectedManifest -notmatch '^[a-fA-F0-9]{64}$') {
        throw 'Manual acceptance requires an isolated, non-CI test machine and independent MSI and manifest digests.'
    }
    $base = (Get-Item -LiteralPath $PackageDirectory).FullName
    $tempRoot = [IO.Path]::GetTempPath()
} else {
    if ($env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or $env:GITHUB_REPOSITORY -ne 'neko233-com/OpenSpine' -or
        $PackageDirectory -or $ExpectedMsi -or $ExpectedManifest) {
        throw 'Requires the isolated GitHub-hosted Windows MSI workflow.'
    }
    $base = "$root/build/delivery"
    $tempRoot = $env:RUNNER_TEMP
}
$manifest = Get-Item -LiteralPath "$base/OpenSpine.manifest" -Force
if ($manifest.Length -gt 8192 -or ($manifest.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Invalid manifest file.' }
$manifestHash = (Get-FileHash -LiteralPath $manifest.FullName).Hash
if ($IsolatedTestMachine -and $manifestHash -ne $ExpectedManifest) { throw 'Unexpected manifest.' }
$rows = @(Get-Content -LiteralPath $manifest.FullName)
$header = @('wang-pc-installer-manifest/1','neko233.openspine',$releaseVersion,'windows-x64','user','AOT','openspine.exe','','','16')
if ($rows.Count -ne 26 -or ($rows[0..9] -join "`n") -cne ($header -join "`n")) { throw 'Unexpected application manifest.' }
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
$total = 0L
for ($i = 0; $i -lt $members.Count; $i++) {
    $fields = $rows[10+$i] -split "`t"
    if ($fields.Count -ne 3 -or $fields[0] -cne $members[$i] -or $fields[1] -notmatch '^[1-9][0-9]{0,7}$' -or
        [long]$fields[1] -gt 16777216 -or $fields[2] -cnotmatch '^[a-f0-9]{64}$') { throw "Invalid member $i" }
    $total += [long]$fields[1]
}
if ($total -gt 33554432) { throw 'Payload exceeds CAB profile.' }
$msi = (Get-Item -LiteralPath "$base/OpenSpine-$($rows[2])-windows-x64.msi").FullName
$sha = (Get-FileHash -LiteralPath $msi).Hash
if ($IsolatedTestMachine) {
    if ($sha -ne $ExpectedMsi) { throw 'Unexpected test installer.' }
} elseif ($sha -ne ((Get-Content -LiteralPath "$msi.sha256") -split ' ')[0]) { throw 'MSI digest mismatch.' }
$installer = "$root/install.ps1"
$location = 'HKCU:\Software\neko233-com\OpenSpine\Msi'
$default = if ([Environment]::GetLogicalDrives() -contains 'D:\') { 'D:\IDE\OpenSpine' } else { 'C:\IDE\OpenSpine' }
if ((& $installer -Plan) -cne $default) { throw 'Default drive selection mismatch.' }
# Refuse a previously registered version even when the install folder is
# missing. This verifier must never remove an existing product.
function Test-ProductRegistered {
    # Refuse the exact current version product visible to this installer session.
    $engine = New-Object -ComObject WindowsInstaller.Installer
    $state = $engine.GetType().InvokeMember('ProductState','GetProperty',$null,$engine,@($productCode))
    return $state -ne -1
}
$custom = Join-Path $tempRoot "OpenSpine custom path $([guid]::NewGuid().ToString('N'))"
foreach ($target in $default,$custom) {
    if (Test-ProductRegistered) { throw 'Product already registered or in an unknown state.' }
    if ((Test-Path -LiteralPath $target) -or (Test-Path -LiteralPath $location)) { throw 'Expected an unused destination and product location.' }
    if ([IO.DriveInfo]::new($target.Substring(0,3)).DriveFormat -ne 'NTFS') { throw 'Expected NTFS.' }
    $planned = & $installer -Msi $msi -Sha256 $sha -Dir $target -Preflight
    if ($planned -ne $target) { throw 'Installer preflight mismatch.' }
}
Write-Host "PASS preflight x64 NTFS default=$default custom=temporary members=16 SHA256 $sha"
if ($PreflightOnly) { return }
foreach ($target in $default,$custom) {
    if ((Test-ProductRegistered) -or (Test-Path -LiteralPath $location)) { throw 'Product already in use.' }
    $options = @{ Msi = $msi; Sha256 = $sha; ManifestSha256 = $manifestHash }
    if ($target -ne $default) { $options.Dir = $target }
    & $installer @options
    try {
        if (!(Test-ProductRegistered)) { throw 'Missing product registration.' }
        if ((Get-ItemPropertyValue -LiteralPath $location -Name InstallDir).TrimEnd('\') -ne $target) { throw 'Wrong registered directory.' }
        foreach ($row in $rows[10..25]) {
            $path,$size,$hash = $row -split "`t"
            $item = Get-Item -LiteralPath (Join-Path $target $path)
            if ($item.Length -ne [long]$size -or (Get-FileHash -LiteralPath $item.FullName).Hash -ne $hash) { throw "Mismatch $path" }
        }
        Push-Location $target
        try {
            & ./openspine.exe production-check
            if ($LASTEXITCODE) { throw 'Self-check failed.' }
            & ./openspine.exe validate examples/ClockworkBird.spx
            if ($LASTEXITCODE) { throw 'SPX validation failed.' }
        } finally { Pop-Location }
        $extra = Join-Path $target 'Added.spx'
        'preserve' | Out-File -LiteralPath $extra -NoClobber
        $again = & $installer @options
        if ($again -cne "OpenSpine already current at $target") { throw 'Repeat installation was not a no-op.' }
        Write-Host "PASS idempotent installation at $target"
        $mismatch = $options.Clone()
        $mismatch.ManifestSha256 = '0' * 64
        try { & $installer @mismatch; throw 'Conflict accepted.' }
        catch { if ($_.Exception.Message -notlike 'Destination already exists*') { throw } }
    } finally {
        $remove = Start-Process "$env:SystemRoot\System32\msiexec.exe" -ArgumentList "/x `"$msi`" /qn /norestart" -PassThru -Wait
        if ($remove.ExitCode) { throw "Uninstall failed $($remove.ExitCode)" }
    }
    if (Test-ProductRegistered) { throw 'Product registration remained after uninstall.' }
    if ((Get-Content -LiteralPath $extra) -cne 'preserve' -or (Get-ItemProperty -LiteralPath $location -Name InstallDir -ErrorAction SilentlyContinue)) { throw 'Uninstall custody failed.' }
    foreach ($row in $rows[10..25]) {
        if (Test-Path -LiteralPath (Join-Path $target ($row -split "`t")[0])) { throw 'Installed member remained.' }
    }
    Remove-Item -LiteralPath $extra
    [IO.Directory]::Delete($target,$false)
    Write-Host "PASS $target NTFS install, 16 hashes, fixture, conflict, uninstall and extra file. SHA256 $sha"
}
if ($ReceiptPath) {
    $kind = if ($IsolatedTestMachine) { 'isolated-manual' } else { 'github-hosted-vm' }
    $receipt = [ordered]@{
        schema = 'openspine-msi-acceptance/1'
        environment = $kind
        completedUtc = [DateTime]::UtcNow.ToString('o')
        osVersion = [Environment]::OSVersion.Version.ToString()
        architecture = 'x64'
        cwang = $env:CWANG
        msi = $sha
        manifest = $manifestHash
        defaultDirectory = $default
        destinations = @('default','custom-with-spaces')
        fileSystem = 'NTFS'
        verifiedMembersPerInstall = $members.Count
        checks = @('registered','production-check','sample','idempotent','conflict','unregistered','members-removed','extra-preserved')
    }
    $bytes = [Text.Encoding]::UTF8.GetBytes(($receipt | ConvertTo-Json))
    $stream = [IO.File]::Open($ReceiptPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write)
    try { $stream.Write($bytes,0,$bytes.Length) } finally { $stream.Dispose() }
}
