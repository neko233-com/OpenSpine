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
$budget = if ($env:OPENSPINE_WATCH_MIB) { $env:OPENSPINE_WATCH_MIB } else { '384' }
do {
    & $program watch-exports-window $budget $IntervalMs @Projects
    $code = $LASTEXITCODE
} while ($code -eq 75)
exit $code
