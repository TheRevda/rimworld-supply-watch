param(
    [string]$GameRoot='D:\SteamLibrary\steamapps\common\RimWorld',
    [string]$DotNet='C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\ThirdParty\DotNet\8.0.412\win-x64\dotnet.exe'
)
$ErrorActionPreference='Stop'
$modRoot=Split-Path -Parent $PSScriptRoot
$managed=Join-Path $GameRoot 'RimWorldWin64_Data\Managed'
if(!(Test-Path (Join-Path $managed 'Assembly-CSharp.dll'))) { throw 'RimWorld Managed assemblies were not found. Pass -GameRoot.' }
$sdkLines=& $DotNet --list-sdks
$sdkLine=$sdkLines | Where-Object { $_ -match '^8\.' } | Select-Object -Last 1
if(!$sdkLine) { throw 'Install the .NET 8 SDK, or pass its dotnet.exe path.' }
$sdkVersion=($sdkLine -split ' ')[0]
$sdkDirectory=[regex]::Match($sdkLine,'\[(.+)\]').Groups[1].Value
$compiler=Join-Path $sdkDirectory "$sdkVersion\Roslyn\bincore\csc.dll"
$out=Join-Path $modRoot 'Mod\1.6\Assemblies'
New-Item -ItemType Directory -Path $out -Force | Out-Null
$build=Join-Path $modRoot 'Build'
New-Item -ItemType Directory -Path $build -Force | Out-Null
$response=Join-Path $build 'compile.rsp'
$compileArgs=@('/nologo','/nostdlib+','/target:library','/langversion:9','/optimize+','/deterministic+','/debug-',"/out:`"$out\SupplyWatch.dll`"")
$compileArgs+=Get-ChildItem -LiteralPath $managed -Filter '*.dll' | ForEach-Object { "/reference:`"$($_.FullName)`"" }
$compileArgs+=Get-ChildItem (Join-Path $modRoot 'Source') -Recurse -Filter '*.cs' | ForEach-Object { '"'+$_.FullName+'"' }
$compileArgs | Set-Content -LiteralPath $response -Encoding utf8
& $DotNet $compiler /noconfig "@$response"
if($LASTEXITCODE -ne 0) { throw "Mod compilation failed: $LASTEXITCODE" }
Write-Output 'Compiled Mod/1.6/Assemblies/SupplyWatch.dll against the locally installed game; no game DLLs were copied.'
