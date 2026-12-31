#requires -Version 7.0
[CmdletBinding()]
param(
    [string]$Compiler,
    [string]$CompilerSha256,
    [switch]$InstallExact,
    [switch]$StageOnly,
    [switch]$Dev,
    [switch]$Portable,
    [switch]$InstallerPlan,
    [string]$SetupEngineSha256,
    [string]$SetupEngine,
    [string]$Output
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if (!$IsWindows -or [Runtime.InteropServices.RuntimeInformation]::OSArchitecture -ne 'X64') {
    throw 'The visible CPU window profile requires Windows x64.'
}
$pin = Get-Content -LiteralPath (Join-Path $root 'profiles/StockWindows.json') -Raw | ConvertFrom-Json
if (!$Compiler) {
    $snapshot = Join-Path $root 'build/toolchain/1.1.0-cbc0c2f8/wang.exe'
    $Compiler = if (Test-Path -LiteralPath $snapshot) { $snapshot } else { Join-Path $root '../wang/target/release/wang.exe' }
}
$Compiler = (Resolve-Path -LiteralPath $Compiler).Path
if (!$CompilerSha256) { $CompilerSha256 = $pin.sha256 }
if ($CompilerSha256 -notmatch '^[0-9a-f]{64}$' -or (Get-FileHash -LiteralPath $Compiler).Hash -ne $CompilerSha256) {
    throw 'Unreviewed Wang compiler. Check the exact compiler path and SHA-256.'
}
if ($SetupEngine) {
    $SetupEngine = (Resolve-Path -LiteralPath $SetupEngine).Path
    if ($SetupEngineSha256 -notmatch '^[0-9a-f]{64}$' -or (Get-FileHash -LiteralPath $SetupEngine).Hash -ne $SetupEngineSha256) {
        throw 'A separately reviewed stock setup engine and SHA256 are required.'
    }
} elseif ($Output -or $SetupEngineSha256) { throw 'Output and engine digest require SetupEngine.' }
if ($StageOnly -and ($InstallerPlan -or $SetupEngine)) { throw 'Installer planning requires the release executable.' }
if ($Output) { $Output = [IO.Path]::GetFullPath($Output) }
$previous = $env:CWANG
$env:CWANG = '0'
function Invoke-StockWang([string[]]$Arguments) {
    & $Compiler @Arguments
    if ($LASTEXITCODE) { throw "Wang $($Arguments[0]) failed ($LASTEXITCODE)." }
}
function Copy-CheckedAsset([string]$Source,[string]$Target,[string]$Digest) {
    if ((Get-FileHash -LiteralPath $Source).Hash -ne $Digest) { throw "Asset digest mismatch for $Source" }
    [IO.Directory]::CreateDirectory((Split-Path -Parent $Target)) | Out-Null
    Copy-Item -LiteralPath $Source -Destination $Target
    if ((Get-FileHash -LiteralPath $Target).Hash -ne $Digest) { throw "Staged asset mismatch for $Target" }
}
Push-Location $root
try {
    if ((Invoke-StockWang @('--version')) -ne "wang $($pin.version)") { throw 'Wang version mismatch' }
    $stage = Join-Path $root 'build/appstage'
    $dest = Join-Path $stage 'build'
    [IO.Directory]::CreateDirectory($dest) | Out-Null
    $locked = (Get-FileHash -LiteralPath 'wang.lock').Hash
    $rows = (Get-Content -LiteralPath 'wang.lock' -Raw) -split '\[\[packages\]\]'
    $cli = @('get','.')
    if ($InstallExact) {
        $cli += '--reachable'
        foreach ($row in $rows[1..($rows.Count-1)]) {
            if ($row -cnotmatch '(?m)^name = "([A-Z][A-Za-z0-9]*)"\r?$') { throw 'Invalid lock alias' }
            $alias = $Matches[1]
            if ($row -cnotmatch '(?m)^commit = "([a-f0-9]{40})"\r?$') { throw "Invalid pin for $alias" }
            $cli += @('--install',$alias,'--commit',$Matches[1])
        }
    }
    $installed = Invoke-StockWang $cli
    if ((Get-FileHash -LiteralPath 'wang.lock').Hash -ne $locked) { throw 'Unexpected package lock change' }
    $fonts = @($installed | ForEach-Object {
        $dir = $_.Trim()
        if ([IO.Path]::IsPathFullyQualified($dir) -and (Test-Path -LiteralPath (Join-Path $dir 'fonts/NotoSansSC-Regular.ttf'))) {
            Join-Path $dir 'fonts'
        }
    })
    if ($fonts.Count -ne 1) { throw 'Expected one installed GUI font source' }
    foreach ($folder in 'src','runtime','tests','examples','storage') {
        foreach ($source in Get-ChildItem -LiteralPath $folder -Recurse -File) {
            $rel = [IO.Path]::GetRelativePath($root,$source.FullName)
            if ($rel -match '\\(build|\.git|\.wang-tmp|\.wang)\\') { continue }
            $target = Join-Path $stage $rel
            [IO.Directory]::CreateDirectory((Split-Path -Parent $target)) | Out-Null
            Copy-Item -LiteralPath $source.FullName -Destination $target
        }
    }
    Copy-Item -LiteralPath 'wang.toml','wang.lock' -Destination $stage
    foreach ($to in $stage,$dest) {
        Copy-CheckedAsset (Join-Path $fonts[0] 'NotoSansSC-Regular.ttf') (Join-Path $to 'fonts/NotoSansSC-Regular.ttf') $pin.font
        Copy-CheckedAsset (Join-Path $fonts[0] 'OFL-NotoSansSC.txt') (Join-Path $to 'fonts/OFL-NotoSansSC.txt') $pin.license
        Copy-CheckedAsset 'assets/openspine.ico' (Join-Path $to 'icons/openspine.ico') $pin.icon
    }
    if ($StageOnly) { return }
    Push-Location $stage
    try {
        Invoke-StockWang @('build-bin','src\EditorMain.wang','--mode','server','--no-plugins','-o','build')
        if ((Get-FileHash 'wang.lock').Hash -ne $locked) { throw 'Staged lock changed' }
        $exe = Join-Path $dest 'openspine.exe'
        & $exe validate examples/ClockworkBird.spx
        if ($LASTEXITCODE) { throw 'Bundled fixture validation failed' }
        & $exe production-check
        if ($LASTEXITCODE) { throw 'Self-check failed' }
        $response = '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"openspine_validate","arguments":{"path":"examples/ClockworkBird.spx"}}}' | & $exe mcp
        if ($LASTEXITCODE) { throw 'MCP did not exit cleanly' }
        $reply = $response | ConvertFrom-Json
        if ($reply.id -ne 1 -or $reply.result.isError -ne $false -or $reply.result.content[0].text -notmatch '^valid bones=3 ') {
            throw 'MCP could not read the bundled project relative to its working directory'
        }
        '{0} {1:N2} MB SHA256 {2}' -f $exe,((Get-Item $exe).Length / 1MB),(Get-FileHash $exe).Hash
    } finally { Pop-Location }
    if ($Dev) {
        $devRoot = Join-Path $root 'build/devstage'
        [IO.Directory]::CreateDirectory($devRoot) | Out-Null
        foreach ($folder in 'src','runtime') {
            foreach ($source in Get-ChildItem -LiteralPath (Join-Path $stage $folder) -Filter '*.wang' -Recurse -File) {
                $relative = [IO.Path]::GetRelativePath($stage,$source.FullName)
                if ($relative -match '\\(build|\.git|\.wang-tmp|\.wang)\\') { continue }
                $target = Join-Path $devRoot $relative
                [IO.Directory]::CreateDirectory((Split-Path -Parent $target)) | Out-Null
                Copy-Item -LiteralPath $source.FullName -Destination $target
            }
        }
        Copy-Item -LiteralPath 'profiles/Dev/wang.toml','profiles/Dev/wang.lock' -Destination $devRoot
        $devOut = Join-Path $devRoot 'build'
        Invoke-StockWang @('build-bin',$devRoot,'--mode','server','--no-plugins','-o',$devOut)
        foreach ($name in 'NotoSansSC-Regular.ttf','OFL-NotoSansSC.txt') {
            $file = Join-Path $dest "fonts/$name"
            Copy-CheckedAsset $file (Join-Path $devOut "fonts/$name") (Get-FileHash -LiteralPath $file).Hash
        }
    }
    if ($Portable) {
        $version = (Select-String -LiteralPath 'wang.toml' -Pattern '^version = "(\d+\.\d+\.\d+)"$').Matches[0].Groups[1].Value
        $dist = [IO.Directory]::CreateDirectory((Join-Path $root 'dist')).FullName
        $archive = Join-Path $dist "OpenSpine-$version-windows-x64.zip"
        $files = [ordered]@{
            'openspine.exe' = $exe
            'icons/openspine.ico' = Join-Path $dest 'icons/openspine.ico'
            'fonts/NotoSansSC-Regular.ttf' = Join-Path $dest 'fonts/NotoSansSC-Regular.ttf'
            'fonts/OFL-NotoSansSC.txt' = Join-Path $dest 'fonts/OFL-NotoSansSC.txt'
            'LICENSE' = Join-Path $root 'LICENSE'
            'README.md' = Join-Path $root 'README.md'
            'README-CN.md' = Join-Path $root 'README-CN.md'
            'docs/AgentGuide.md' = Join-Path $root 'docs/AgentGuide.md'
            'docs/StockDesktop.md' = Join-Path $root 'docs/StockDesktop.md'
            'docs/WindowsDistribution.md' = Join-Path $root 'docs/WindowsDistribution.md'
            'docs/SPX.md' = Join-Path $root 'docs/SPX.md'
            'profiles/StockWindows.json' = Join-Path $root 'profiles/StockWindows.json'
        }
        foreach ($name in 'ClockworkBird','ClockworkBirdMesh','ClockworkBirdMeshPreview','ClockworkBirdRegions') {
            $files["examples/$name.spx"] = Join-Path $stage "examples/$name.spx"
        }
        $temporary = Join-Path $dest ("portable-" + [guid]::NewGuid().ToString('N') + '.zip')
        try {
            $zip = [IO.Compression.ZipFile]::Open($temporary,'Create')
            try {
                foreach ($entry in $files.GetEnumerator()) {
                    $item = $zip.CreateEntry($entry.Key,[IO.Compression.CompressionLevel]::Optimal)
                    $item.LastWriteTime = [DateTimeOffset]'2000-01-01T00:00:00Z'
                    $inputStream = [IO.File]::OpenRead($entry.Value)
                    try {
                        $outputStream = $item.Open()
                        try { $inputStream.CopyTo($outputStream) }
                        finally { $outputStream.Dispose() }
                    } finally { $inputStream.Dispose() }
                }
            } finally { $zip.Dispose() }
            $zip = [IO.Compression.ZipFile]::OpenRead($temporary)
            try {
                if ($zip.Entries.Count -ne $files.Count) { throw 'Portable file count mismatch' }
                foreach ($item in $zip.Entries) {
                    $stream = $item.Open()
                    try { $digest = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($stream)) }
                    finally { $stream.Dispose() }
                    if ($digest -ne (Get-FileHash -LiteralPath $files[$item.FullName]).Hash) { throw "Portable verification failed for $($item.FullName)" }
                }
            } finally { $zip.Dispose() }
            [IO.File]::Move($temporary,$archive,$false)
        } finally {
            if (Test-Path -LiteralPath $temporary) { Remove-Item -LiteralPath $temporary }
        }
        '{0} {1:N2} MB SHA256 {2}' -f $archive,((Get-Item $archive).Length / 1MB),(Get-FileHash $archive).Hash
    }
    if ($InstallerPlan -or $SetupEngine) {
        $plan = Join-Path $root "build/installer-plan-$([guid]::NewGuid().ToString('N'))"
        & "$PSScriptRoot/PlanWindows.ps1" -Compiler $Compiler -CompilerSha256 $CompilerSha256 `
            -Executable $exe -ExecutableSha256 (Get-FileHash -LiteralPath $exe).Hash `
            -AssetDirectory $dest -NewDirectory $plan -InstallExact:$InstallExact
        Write-Host "Windows dry run and local recipe in $plan"
        if ($SetupEngine) {
            $recipe = Join-Path $plan 'OpenSpine.recipe'
            $manifest = Get-Content -LiteralPath (Join-Path $plan 'OpenSpine.manifest')
            if (!$Output) { $Output = Join-Path $plan "OpenSpine-$($manifest[2])-setup.exe" }
            $pack = @('run','tools/PackageWindows.wang','--','--setup-engine',$SetupEngine,
                '--engine-sha256',$SetupEngineSha256.ToLowerInvariant(),'--recipe',$recipe,
                '--recipe-sha256',(Get-FileHash -LiteralPath $recipe).Hash.ToLowerInvariant(),
                '--version',$manifest[2],'--output',$Output)
            Invoke-StockWang $pack
        }
    }
} finally {
    Pop-Location
    $env:CWANG = $previous
}
