#requires -Version 7.0
# Cross-platform pure PowerShell control. Parse the exact functions, then
# invoke only the pure ProductCode and synthetic manifest helpers. Never
# dot-source or execute either installer, create COM objects or install MSI.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
function Read-InstallerAst([string]$Path) {
    $tokens = $null
    $errors = $null
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Path,[ref]$tokens,[ref]$errors)
    if ($errors.Count) { throw ($errors | Out-String) }
    return $ast
}
function Extract-Function($Ast,[string]$Name) {
    $functions = @($Ast.FindAll({
        param($node)
        $node -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -ceq $Name
    },$false))
    if ($functions.Count -ne 1) { throw "Expected one top-level function $Name" }
    return [scriptblock]::Create($functions[0].Extent.Text)
}
$install = Read-InstallerAst "$root/install.ps1"
$verify = Read-InstallerAst "$root/tools/VerifyWindowsMsi.ps1"
$goldens = [ordered]@{
    '0.2.0' = '{C383E696-25EE-846A-A257-1269C9C5E627}'
    '0.2.1' = '{7C45F36F-50BA-8864-A390-D7059BC9579A}'
    '255.255.65535' = '{AC809C86-749E-8FD1-A4C1-DCF959A1F35C}'
    '0.0.0' = '{CC67FBF6-2726-805C-AA7C-8834B2113CA2}'
}
foreach ($ast in $install,$verify) {
    . (Extract-Function $ast 'Get-OpenSpineProductCode')
    foreach ($version in $goldens.Keys) {
        if ((Get-OpenSpineProductCode $version) -cne $goldens[$version]) { throw "ProductCode mismatch: $version" }
    }
    foreach ($bad in '', '00.2.0', '0.02.0', '0.2.00', '256.2.0', '0.256.0', '0.2.65536', '0.2', '0.2.0.1', "0.2.0`n") {
        $refused = $false
        try { $null = Get-OpenSpineProductCode $bad } catch {
            if ($_.Exception.Message -cne 'Invalid canonical Windows MSI product version.') { throw }
            $refused = $true
        }
        if (!$refused) { throw "Invalid version accepted: $bad" }
    }
    # No arbitrary version parameter or second fixed ProductState code.
    $content = $ast.Extent.Text
    if ($content -notmatch '(?m)^\$releaseVersion = ''0\.2\.0''\r?$' -or
        $content -notmatch '(?m)^\$productCode = Get-OpenSpineProductCode \$releaseVersion\r?$' -or
        ([regex]::Matches($content,"'ProductState','GetProperty',\`$null,\`$engine,@\(\`$productCode\)")).Count -ne 1) {
        throw 'Unexpected fixed release/ProductState selection.'
    }
}
. (Extract-Function $install 'Test-OpenSpinePayload')
$members = @(
    'docs/AgentGuide.md','docs/SPX.md','docs/StockDesktop.md','docs/WindowsDistribution.md',
    'examples/ClockworkBird.spx','examples/ClockworkBirdMesh.spx','examples/ClockworkBirdMeshPreview.spx','examples/ClockworkBirdRegions.spx',
    'fonts/NotoSansSC-Regular.ttf','fonts/OFL-NotoSansSC.txt','icons/openspine.ico','LICENSE','openspine.exe',
    'profiles/StockWindows.json','README-CN.md','README.md'
)
$dir = [IO.Path]::Combine([IO.Path]::GetTempPath(),"openspine-msi-identity-$([guid]::NewGuid().ToString('N'))")
[void][IO.Directory]::CreateDirectory($dir)
try {
    $rows = @()
    foreach ($member in $members) {
        $path = Join-Path $dir $member
        [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($path))
        [IO.File]::WriteAllBytes($path,[byte[]]@(120))
        $rows += "$member`t1`t2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881"
    }
    function SyntheticManifestDigest([string]$Version) {
        $header = @('wang-pc-installer-manifest/1','neko233.openspine',$Version,'windows-x64','user','AOT','openspine.exe','','','16')
        $bytes = [Text.Encoding]::UTF8.GetBytes((($header + $rows) -join "`n") + "`n")
        $algorithm = [Security.Cryptography.SHA256]::Create()
        try { return [BitConverter]::ToString($algorithm.ComputeHash($bytes)).Replace('-','') }
        finally { $algorithm.Dispose() }
    }
    $prior = SyntheticManifestDigest '0.2.0'
    $next = SyntheticManifestDigest '0.2.1'
    if ($prior -eq $next -or !(Test-OpenSpinePayload $dir '0.2.0' $prior) -or !(Test-OpenSpinePayload $dir '0.2.1' $next) -or
        (Test-OpenSpinePayload $dir '0.2.0' $next) -or (Test-OpenSpinePayload $dir '0.2.1' $prior)) {
        throw 'Synthetic exact version/manifest tuple mismatch.'
    }
    [IO.File]::WriteAllBytes((Join-Path $dir 'README.md'),[byte[]]@(121))
    if (Test-OpenSpinePayload $dir '0.2.0' $prior) { throw 'Modified synthetic member accepted.' }
} finally {
    [IO.Directory]::Delete($dir,$true)
}
Write-Output 'PASS both exact ProductCode helpers, 4 goldens, 10 invalid versions per helper, exact/crossed synthetic manifests and modified-member refusal (pure PowerShell, no COM/MSI install)'
