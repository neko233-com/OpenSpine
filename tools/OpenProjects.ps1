# Launch independent native windows in one working root.
[CmdletBinding()]
param(
    [Parameter(Mandatory, Position=0)][string]$Editor,
    [Parameter(Mandatory, Position=1, ValueFromRemainingArguments)][string[]]$Project
)
$ErrorActionPreference = 'Stop'
$env:CWANG = '0'
if ($Project.Count -gt 32) { throw 'At most 32 projects per launch' }
$exe = (Get-Command -CommandType Application -Name $Editor -ErrorAction Stop | Select-Object -First 1).Source
$seen = @{}
$inputs = foreach ($item in $Project) {
    $file = Get-Item -LiteralPath $item -Force
    if ($file.PSIsContainer -or $file.Extension -cne '.spx' -or ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $file.FullName -match '["\r\n]') {
        throw "Expected a regular .spx file: $item"
    }
    if ($seen.ContainsKey($file.FullName)) { throw "Repeated project: $item" }
    $seen[$file.FullName] = $true
    $file.FullName
}
$editors = foreach ($file in $inputs) {
    Start-Process -FilePath $exe -WorkingDirectory (Get-Location).Path -ArgumentList ('"' + $file + '"') -PassThru
}
$failed = $false
foreach ($child in $editors) {
    $child.WaitForExit()
    if ($child.ExitCode -ne 0) { $failed = $true }
}
if ($failed) { throw 'One or more editor windows failed' }
