param([string]$GameRoot='D:\SteamLibrary\steamapps\common\RimWorld')
$ErrorActionPreference='Stop'
$repoRoot=Split-Path -Parent $PSScriptRoot
$source=(Resolve-Path (Join-Path $repoRoot 'Mod')).Path
$modsRoot=(Resolve-Path (Join-Path $GameRoot 'Mods')).Path
$destination=[IO.Path]::GetFullPath((Join-Path $modsRoot 'SupplyWatch'))
if($destination -ne (Join-Path $modsRoot 'SupplyWatch')) { throw 'Unexpected mod destination' }
if(Test-Path -LiteralPath $destination) {
    $existing=Get-Item -LiteralPath $destination
    if($existing.LinkType -ne 'Junction' -or $existing.Target -ne $source) { throw 'SupplyWatch already exists at the destination and is not this checkout; nothing was overwritten.' }
} else { New-Item -ItemType Junction -Path $destination -Target $source | Out-Null }
$profile=Join-Path $repoRoot 'TestProfile'
New-Item -ItemType Directory -Path (Join-Path $profile 'Config') -Force | Out-Null
'Supply Watch isolated validation profile' | Set-Content (Join-Path $profile 'supplywatch-test-profile')
@'
<?xml version="1.0" encoding="utf-8"?>
<ModsConfigData><version>1.6.4871 rev590</version><activeMods><li>ludeon.rimworld</li><li>therevda.supplywatch</li></activeMods><knownExpansions><li>ludeon.rimworld.royalty</li><li>ludeon.rimworld.ideology</li><li>ludeon.rimworld.biotech</li><li>ludeon.rimworld.anomaly</li><li>ludeon.rimworld.odyssey</li></knownExpansions></ModsConfigData>
'@ | Set-Content (Join-Path $profile 'Config\ModsConfig.xml') -Encoding utf8
Write-Output "Test profile: $profile"
Write-Output 'Installed one junction to this mod checkout. Existing saves and mod configurations were not edited.'
