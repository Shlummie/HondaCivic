param(
    [string]$GameRoot = $(if ($env:GMOD_ROOT) { $env:GMOD_ROOT } else { 'C:\Program Files (x86)\Steam\steamapps\common\GarrysMod' }),
    [string]$Blender = 'blender',
    [string]$Python = 'python',
    [string]$Asset = '',
    [switch]$SkipExport
)
$ErrorActionPreference = 'Stop'
$project = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$env:GMOD_ROOT = $GameRoot
if (-not $SkipExport) {
    if (-not $Asset) { $Asset = Join-Path $project 'outputs\2004-Honda-Civic-Coupe-Optimized\2004_Honda_Civic_Coupe_Optimized.blend' }
    & $Blender --background $Asset --python (Join-Path $PSScriptRoot 'export_civic.py') *> (Join-Path $PSScriptRoot 'export.log')
    if ($LASTEXITCODE -ne 0) { throw 'Blender export failed; inspect export.log.' }
}
& $Python (Join-Path $PSScriptRoot 'build_vehicle_script.py')
if ($LASTEXITCODE -ne 0) { throw 'Vehicle script generation failed.' }
$game = Join-Path $PSScriptRoot 'game'
New-Item -ItemType Directory -Force -Path (Join-Path $game 'models\civic2004') | Out-Null
$searchGame = $game.Replace('\', '/')
$gmod = $GameRoot.Replace('\', '/')
Set-Content -Path (Join-Path $game 'gameinfo.txt') -Value ('"GameInfo" { "game" "Civic model build" FileSystem { SteamAppId 4000 SearchPaths { Game "' + $searchGame + '" Game "' + $gmod + '/garrysmod" Game "' + $gmod + '/sourceengine" } } }')
& (Join-Path $GameRoot 'bin\win64\studiomdl.exe') -game $game (Join-Path $PSScriptRoot 'source\civic_2004.qc') *> (Join-Path $PSScriptRoot 'compile.log')
if ($LASTEXITCODE -ne 0) { throw 'Source compile failed; inspect compile.log.' }
Copy-Item -Path (Join-Path $game 'models\civic2004\civic_2004.*') -Destination (Join-Path $project 'outputs\GMod-Civic\honda_civic_2004\models\civic2004')
Write-Output 'Built outputs\GMod-Civic\honda_civic_2004. Installation is separate.'
