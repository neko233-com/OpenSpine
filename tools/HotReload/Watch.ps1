# Supply the native OpenSpine binary and paths relative to the working root.
param(
    [Parameter(Mandatory, Position=0)][string]$OpenSpine,
    [Parameter(Mandatory, Position=1)][int]$IntervalMs,
    [Parameter(Mandatory, Position=2, ValueFromRemainingArguments)][string[]]$Projects
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$env:CWANG = '0'
$program = (Get-Item -LiteralPath $OpenSpine -ErrorAction Stop).FullName
& $program watch-exports $IntervalMs @Projects
exit $LASTEXITCODE
