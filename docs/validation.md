# Validation record

## 0.2.0 demo and art update — 12 December 2026

The offline desktop demo was checked through its UI: delivery, advance-hour history, model rotation, save, reset and load. The restored scenario retained stock and hour values. A layout issue at Windows display scaling was corrected; all six rows and the explanatory footer were visually checked. Thirteen Python tests now cover content, snapshot validation, bounded simulation history and exported art contracts, in addition to the existing 17 C# policy assertions.

The original Blender prop has editable UV-mapped source, a self-contained GLB, meter-scale sizing and twelve rendered views. See `Art/README.md` for scope. The Windows executable is bundled with PyInstaller; it requires no Python installation and does not connect to the game.

The game adapter assembly is unchanged from the tested 0.1.0 release. This update adds preview artwork and localized presentation text. The local game has updated to 1.7.5028 with a different engine, so the 1.6 adapter has not been rebuilt against it and is not advertised as 1.7 compatible. The native game checks below are the original 1.6 record.

## Original 1.6 game integration — 11 December 2026

Checked on 11 December 2026 with the installed Windows game reporting **RimWorld 1.6.4871 rev591**. The installation's text version file reports rev590; the runtime-reported version is the one used here. The integration fixture was run in a separate profile with only Core and Supply Watch active (confirmed in the generated save metadata). It also passed in an earlier profile with all five installed expansions active. No DLC was required.

## Automated checks

- **17 engine-independent C# assertions**: shortage thresholds, disabled targets, clamping, coverage, endpoint rates, duplicate timestamps, clock regression, capacity, mismatched buffers and overflow-safe rate arithmetic.
- **5 Python content tests**: well-formed XML, translation key/placeholder parity, resource definition contracts, literal UI translation coverage and a package containing only the mod's own assembly.
- **19 actual game integration assertions**: six loaded definitions, tab class resolution, allowed/forbidden stack counts, inspectable examples, destroyed/despawned/respawned stacks, shortage selection, deficit, home-map alerts and muting, disabled targets, native Scribe round trips, history retention, refresh behavior and a complete native test save.

The in-game fixture finished with `RESULT failures=0`. Its [captured report](integration-results.txt) is included; the generated colony and game assemblies are not.

CI runs only the portable C# and Python checks on Windows and Linux. It does not launch RimWorld or validate the game adapter.

## Repeat the isolated integration fixture

Build the mod, then run `Scripts/prepare_test.ps1` with your game path. The script creates one `Mods/SupplyWatch` junction pointing at this checkout. It refuses to replace an existing unrelated directory. It writes only the checkout's `TestProfile`, leaving the normal game profile alone.

Launch the game with these arguments, replacing the profile path:

```text
-quicktest -SupplyWatchValidate -savedatafolder="C:\path\to\rimworld-supply-watch\TestProfile"
```

This deliberately generates test stacks and saves `SupplyWatch_Validation` inside that profile. Do not use the validation flag with a real colony. The marker file and explicit flag are both required. Review `TestProfile/supplywatch-validation.txt` after the dashboard opens. A new process can run the fixture again; loading a save in the same process cannot repeat it.

## UI and full save reload

The UI session below had the five installed expansions enabled. The native game UI was used to filter for steel, change its target from 75 to 125 and jump to a counted stack. Enabling forbidden stock included the starting colony supplies. After several real game hours, the history graphs contained scheduled observations. Medicine's target was changed from 15 to 40, producing a shortfall of 10 and the native shortage alert.

The colony was saved as `SupplyWatch_UI_Roundtrip` through the normal Save dialog and loaded through Load game in the same process. Reopening Supplies retained medicine target 40, steel target 125, the enabled forbidden-stock option and the sampled graphs. The published dashboard image is cropped from that actual reloaded session; its history was not generated for the screenshot. The initial rise reflects enabling forbidden stock, not production.

English layout was visually checked. Brazilian Portuguese has matching keys and placeholders, but has not had an in-game visual pass.

## Remaining coverage

RimWorld 1.7, other platforms' game runtimes, heavily modded colonies, long-running performance, removing the mod from established saves and all DLC combinations have not been validated. There is no claim of Workshop certification or Path of Titans SDK compatibility.
