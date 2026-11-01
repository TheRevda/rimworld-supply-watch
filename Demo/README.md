# Offline desktop demo

This is a fictional, interactive simulation of the reserve-dashboard idea. It does not load a colony, connect to RimWorld, or modify game files. It runs even if you do not own RimWorld.

On Windows, extract the demo release and run `SupplyWatchDemo.exe`. From source, run `python Demo/demo.py` with Python 3.11+ and Tk installed. No pip packages are needed at runtime.

- **Advance 1 hour** records a sample and applies the scenario's fixed usage.
- **Auto run** advances a simulated hour every 1.8 seconds; pause it any time.
- **+20 units** makes a delivery; the next scheduled sample records the new stock.
- Change a target and press Enter or move focus. Allowed values: 0–100,000.
- Toggle a row's alert independently of its target.
- **Save snapshot / Load snapshot** write/read `supply-watch-demo.json` in the working directory. Run from an extracted folder you can write to. Malformed snapshots are rejected without replacing the current state.
- Click the field case or use the rotation buttons to cycle through 12 Blender-rendered views.

The viewer uses rendered images, not a real-time 3D renderer. The actual editable `.blend` and exported `.glb` are included separately under `Art/Exports`. The demo does not claim that the model appears as a 3D world object in RimWorld.

The initial stock and usage rates are invented. Net stock changes and shortage targets are useful to explore the interface; they are not forecasts calibrated against actual gameplay.

To rebuild the Windows executable, install PyInstaller in a development environment and run `Scripts/build_demo.ps1`. The original Blender asset generator is `Art/build_fieldcase.py`.
