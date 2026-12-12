# Supply Watch

A small RimWorld mod for a common colony problem: knowing whether there is enough stock left before something runs out.

Supply Watch adds a **Supplies** tab with reserve targets, shortage alerts and a compact stock history. Each map has its own settings. It reads existing items; it does not create supplies, change hauling jobs or alter production recipes.

**Target: RimWorld 1.6.** No DLC, Harmony or other mod dependencies. This is an independent, AI-assisted portfolio project, not an official Ludeon or Alderon product. It is not a Path of Titans mod.

## Try it without the game

[Download the offline Windows demo](https://github.com/TheRevda/rimworld-supply-watch/releases/tag/v0.2.0). It lets you change reserves, make deliveries, advance time, mute alerts and save/load a fictional scenario. It does not read or modify RimWorld saves. Python source is included for other platforms.

The visual update adds an **original Blender field case**, with a contoured shell, curved handle, latches, hinge pins, UVs and material slots. The demo cycles through twelve rendered views; the editable [Blender source and GLB](Art/Exports) are included for actual 3D inspection. This is a presentation asset, not a new 3D world object in RimWorld.

![Actual offline demo with fictional stock history](docs/images/demo.png)

See [demo controls](Demo/README.md) and [the asset breakdown](Art/README.md). The mod itself still targets 1.6. The installed game updated to 1.7 after the original validation; 1.7 compatibility is not claimed.

## Inside RimWorld

![Supply Watch running in RimWorld](docs/images/dashboard.png)

## What it does

- Tracks prepared meals, medicine, components, steel, wood and chemfuel.
- Lets you set a reserve from 0 to 100,000 item units. Zero disables that shortage.
- Shows the shortfall and lets you jump to a counted stack.
- Supports map-wide and individual alert muting, search, and a shortages filter.
- Samples stock every in-game hour, retaining the latest 48 samples per resource.
- Saves targets, alert settings and history with the colony.
- Includes English and Brazilian Portuguese text.

The history is a record of **net stock changes**, including transfers and deliveries. It is not a consumption model or a prediction of when supplies will run out.

## Install

1. Download the ZIP from [Releases](https://github.com/TheRevda/rimworld-supply-watch/releases).
2. Extract `SupplyWatch` into your RimWorld `Mods` directory. The result should contain `Mods/SupplyWatch/About/About.xml`.
3. Enable **Supply Watch** after Core in the game's Mods menu and restart when prompted.
4. Open a colony and select **Supplies** on the bottom bar.

Keep a backup before changing an established colony's mod list. Adding the mod creates its map data on demand. Removing it removes the dashboard and alerts; removal from existing saves has not been compatibility-tested. Workshop distribution and RimWorld 1.7 support are not included.

## What counts as stock?

Visible, spawned stacks on the current map, including shelves and floor stacks. Forbidden stacks are excluded unless you enable the option. Inventories, carried items, caravans, fogged items and contents inside other containers are excluded. A counted stack may still be unreachable or deteriorating. Meals are item units, not nutrition; medicines are combined units, not equivalent medical potency. Advanced components are not industrial components.

Counts refresh each game hour or when you press **Refresh stock**. Manual refresh does not add history samples. The shortage notification checks player home maps; the dashboard can inspect the currently selected map.

## Build and check

You need a licensed local installation of RimWorld 1.6 and a .NET 8 SDK. Game assemblies are referenced locally and are never included in this repository or release.

```powershell
./Scripts/build.ps1 -GameRoot 'D:\SteamLibrary\steamapps\common\RimWorld' -DotNet 'C:\Program Files\dotnet\dotnet.exe'
dotnet run --project Tests/CoreTests
python -m unittest discover -s Tests -p 'test_*.py'
./Scripts/package.ps1
```

The build script also accepts the bundled .NET 8 SDK from an installed Unreal Engine. Pass your own paths rather than relying on its development-machine defaults.

See [validation notes](docs/validation.md) for the actual checks and remaining limits, and [design notes](docs/design.md) for the code structure and tradeoffs.

## Why I made this

I wanted a project that connects working C# code to a real game's data, UI, update loop and save system. Keeping the stock policy independent made the boundary cases cheap to test, while the in-game fixture checks the parts a standalone test cannot: XML definitions, item spawning, forbidden flags, alerts and native serialization.

AI assistance was used for implementation, testing and documentation. This repository documents a current project with real version history; it does not claim earlier professional modding experience.

Code is MIT licensed. RimWorld and its assets belong to their respective owners; the dashboard references installed vanilla icons and redistributes none of those assets.
