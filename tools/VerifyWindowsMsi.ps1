#requires -Version 7.0
# Manual mode is exclusively for an isolated, disposable Windows x64 test
# machine. Both reviewed hashes must be supplied independently of the files.
[CmdletBinding()]
param(
    [switch]$IsolatedTestMachine,
    [string]$PackageDirectory,
    [string]$ExpectedMsi,
    [string]$ExpectedManifest
)
$ErrorActionPreference = 'Stop'
if (!$IsWindows -or $env:CWANG -ne '0' -or [Runtime.InteropServices.RuntimeInformation]::OSArchitecture -ne 'X64') {
    throw 'Requires Windows x64 and CWANG=0.'
}
$root = Split-Path -Parent $PSScriptRoot
if ($IsolatedTestMachine) {
    if ($env:CI -or !$PackageDirectory -or $ExpectedMsi -notmatch '^[a-fA-F0-9]{64}$' -or $ExpectedManifest -notmatch '^[a-fA-F0-9]{64}$') {
        throw 'Manual acceptance requires an isolated, non-CI test machine and independent MSI and manifest digests.'
    }
    $base = (Get-Item -LiteralPath $PackageDirectory).FullName
    if ((Get-FileHash -LiteralPath "$base/OpenSpine.manifest").Hash -ne $ExpectedManifest) { throw 'Unexpected manifest.' }
    $tempRoot = [IO.Path]::GetTempPath()
} else {
    if ($env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or $env:GITHUB_REPOSITORY -ne 'neko233-com/OpenSpine' -or
        $PackageDirectory -or $ExpectedMsi -or $ExpectedManifest) {
        throw 'Requires the isolated GitHub-hosted Windows MSI workflow.'
    }
    $base = "$root/build/delivery"
    $tempRoot = $env:RUNNER_TEMP
}
$rows = @(Get-Content -LiteralPath "$base/OpenSpine.manifest")
if ($rows.Count -ne 26 -or $rows[2] -notmatch '^[0-9]+\.[0-9]+\.[0-9]+$' -or $rows[1] -cne 'neko233.openspine' -or $rows[3] -cne 'windows-x64') { throw 'Unexpected application manifest.' }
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
    # Refuse an existing 0.2.0 product visible to this installer session.
    $engine = New-Object -ComObject WindowsInstaller.Installer
    foreach ($code in $engine.Products) {
        if ($code -eq '{C383E696-25EE-846A-A257-1269C9C5E627}') { return $true }
    }
    return $false
}
if ($rows[2] -cne '0.2.0' -or ($IsolatedTestMachine -and (Test-ProductRegistered))) { throw 'Unexpected version or registered product.' }
$custom = Join-Path $tempRoot "OpenSpine custom path $([guid]::NewGuid().ToString('N'))"
foreach ($target in $default,$custom) {
    if ((Test-Path -LiteralPath $target) -or (Test-Path -LiteralPath $location)) { throw 'Expected an unused destination and product location.' }
    if ([IO.DriveInfo]::new($target.Substring(0,3)).DriveFormat -ne 'NTFS') { throw 'Expected NTFS.' }
    $options = @{ Msi = $msi; Sha256 = $sha }
    if ($target -ne $default) { $options.Dir = $target }
    & $installer @options
    try {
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
        try { & $installer @options; throw 'Conflict accepted.' }
        catch { if ($_.Exception.Message -notlike 'Destination already exists*') { throw } }
    } finally {
        $remove = Start-Process "$env:SystemRoot\System32\msiexec.exe" -ArgumentList "/x `"$msi`" /qn /norestart" -PassThru -Wait
        if ($remove.ExitCode) { throw "Uninstall failed $($remove.ExitCode)" }
    }
    if ($IsolatedTestMachine -and (Test-ProductRegistered)) { throw 'Product registration remained after uninstall.' }
    if ((Get-Content -LiteralPath $extra) -cne 'preserve' -or (Get-ItemProperty -LiteralPath $location -Name InstallDir -ErrorAction SilentlyContinue)) { throw 'Uninstall custody failed.' }
    foreach ($row in $rows[10..25]) {
        if (Test-Path -LiteralPath (Join-Path $target ($row -split "`t")[0])) { throw 'Installed member remained.' }
    }
    Remove-Item -LiteralPath $extra
    [IO.Directory]::Delete($target,$false)
    Write-Host "PASS $target NTFS install, 16 hashes, fixture, conflict, uninstall and extra file. SHA256 $sha"
}
