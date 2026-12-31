#requires -Version 5.1
[CmdletBinding()]
param([string]$Msi, [string]$Sha256, [string]$Dir, [switch]$Plan)
& "$PSScriptRoot/../install.ps1" @PSBoundParameters
