"""Package the offline demo, asset source and runtime licenses after build_demo.ps1."""
from pathlib import Path
import sys, zipfile, hashlib, importlib.metadata
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'Releases'; OUT.mkdir(exist_ok=True)
version='0.2.0'; demo=OUT/f'SupplyWatchDemo-{version}-Windows.zip'; art=OUT/f'SupplyWatch-FieldCase-Source-{version}.zip'
if demo.exists() or art.exists(): raise SystemExit('A release archive already exists. Nothing overwritten.')
python_license=Path(sys.base_prefix)/'LICENSE.txt'
tk_license=Path(sys.base_prefix)/'tcl/tk8.6/license.terms'
distribution=importlib.metadata.distribution('pyinstaller')
copying=next(distribution.locate_file(p) for p in distribution.files if p.name=='COPYING.txt')
for p in [python_license,tk_license,copying,OUT/'SupplyWatchDemo.exe']:
    if not p.exists(): raise SystemExit('Required file missing: '+str(p))
with zipfile.ZipFile(demo,'w',zipfile.ZIP_DEFLATED) as z:
    z.write(OUT/'SupplyWatchDemo.exe','SupplyWatchDemo.exe'); z.write(ROOT/'Demo/README.md','README.md')
    z.write(ROOT/'LICENSE','LICENSE'); z.write(ROOT/'Demo/THIRD_PARTY_NOTICES.md','THIRD_PARTY_NOTICES.md')
    z.write(python_license,'licenses/Python-LICENSE.txt'); z.write(tk_license,'licenses/TclTk-LICENSE.txt'); z.write(copying,'licenses/PyInstaller-COPYING.txt')
with zipfile.ZipFile(art,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted((ROOT/'Art/Exports').iterdir()):
        if p.is_file() and p.suffix!='.blend1': z.write(p,'Art/Exports/'+p.name)
    z.write(ROOT/'Art/build_fieldcase.py','Art/build_fieldcase.py'); z.write(ROOT/'Art/README.md','Art/README.md'); z.write(ROOT/'LICENSE','LICENSE')
    z.writestr('README.md','# Field case source\n\nOpen Art/Exports/SupplyWatch_FieldCase.blend or import the GLB beside it.\n\nTo regenerate from this extracted directory:\n\nblender --background --factory-startup --python-exit-code 1 --python Art/build_fieldcase.py\n\nSee Art/README.md for asset details and limitations.\n')
with (OUT/'SHA256SUMS.txt').open('a') as sums:
    for p in [demo,art]:
        with zipfile.ZipFile(p) as z: assert z.testzip() is None
        sha=hashlib.sha256(p.read_bytes()).hexdigest(); sums.write(sha+'  '+p.name+'\n'); print(p.name,p.stat().st_size,sha)
