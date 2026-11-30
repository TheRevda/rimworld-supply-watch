param([string]$Python='python')
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$assets=(Resolve-Path (Join-Path $root 'Demo/assets')).Path
Push-Location $root
try {
    & $Python -m PyInstaller --noconfirm --windowed --onefile --name SupplyWatchDemo --add-data "$assets;assets" --distpath Releases --workpath Build/demo --specpath Build Demo/demo.py
    if($LASTEXITCODE -ne 0){ throw 'Demo packaging failed.' }
} finally { Pop-Location }
