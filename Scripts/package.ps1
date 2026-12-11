param([string]$Version='0.1.0')
$ErrorActionPreference='Stop'
if($Version -notmatch '^\d+\.\d+\.\d+$') { throw 'Version must be major.minor.patch.' }
$root=Split-Path -Parent $PSScriptRoot
if(!(Test-Path (Join-Path $root 'Mod/1.6/Assemblies/SupplyWatch.dll'))) { throw 'Build the mod first.' }
$output=Join-Path $root 'Releases'
$stage=Join-Path $root "Build/package-$Version"
if(Test-Path $stage) { throw 'Package staging already exists. Choose a new version or review and remove the old staging directory.' }
New-Item -ItemType Directory -Path $stage -Force | Out-Null
$package=Join-Path $stage 'SupplyWatch'
Copy-Item -LiteralPath (Join-Path $root 'Mod') -Destination $package -Recurse
Copy-Item -LiteralPath (Join-Path $root 'LICENSE') -Destination $package
Copy-Item -LiteralPath (Join-Path $root 'INSTALL.md') -Destination (Join-Path $package 'README.md')
$dlls=@(Get-ChildItem -LiteralPath $package -Recurse -Filter '*.dll')
if($dlls.Count -ne 1 -or $dlls[0].Name -ne 'SupplyWatch.dll') { throw 'Unexpected assembly in package.' }
New-Item -ItemType Directory -Path $output -Force | Out-Null
$archive=Join-Path $output "SupplyWatch-$Version-RimWorld1.6.zip"
if(Test-Path $archive) { throw 'Release archive already exists; nothing overwritten.' }
Compress-Archive -LiteralPath $package -DestinationPath $archive
$hash=(Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
"$hash  $([IO.Path]::GetFileName($archive))" | Set-Content (Join-Path $output 'SHA256SUMS.txt') -Encoding ascii
Write-Output "$archive`nSHA256 $hash"
