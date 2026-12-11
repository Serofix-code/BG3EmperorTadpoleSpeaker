# Builds EmperorTadpoleSpeaker.pak from src\ with LSLib Divine.
# Usage: .\build.ps1 [-Divine <path to Divine.exe>]
param(
    [string]$Divine = "E:\Vortex Mods\baldursgate3\ExportTool-v1.20.4\tools\Divine.exe"
)
$ErrorActionPreference = "Stop"
$root  = $PSScriptRoot
$src   = Join-Path $root "src"
$stage = Join-Path $root "build\stage"
$out   = Join-Path $root "build\EmperorTadpoleSpeaker.pak"

if (-not (Test-Path $Divine)) { throw "Divine.exe not found at $Divine" }
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Force $stage | Out-Null
Copy-Item "$src\*" $stage -Recurse

if (Test-Path $out) { Remove-Item $out -Force }
& $Divine -g bg3 -a create-package -s $stage -d $out -c lz4
if (-not (Test-Path $out)) { throw "pak not created" }
Write-Host "Built $out"
