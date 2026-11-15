# Design notes

The mod has three boundaries:

| Layer | Responsibility |
| --- | --- |
| `Source/Core` | Target limits, shortage status, bounded history and time-based net change; no game dependencies |
| `Source/Game` | Map scans, Scribe persistence, alerts and the Supplies window |
| `Mod/Defs` and `Mod/Languages` | Resource groups, tab registration and translated text |

## Scanning rather than patching

One scan per game hour walks the game's existing haulable-item list. A lookup maps item definitions to reserve groups. Counts are cached for the UI and alerts; opening the window does not rescan every frame. This avoids Harmony patches and avoids replacing hauling or stockpile behavior. Manual refresh is available because an hourly cache is deliberately not instantaneous.

The six groups are small and explicit. They use exact vanilla ThingDefs rather than a broad category that could accidentally include raw meat as prepared food. A future resource can be added with another `ReserveDef`, but arbitrary third-party content combinations have not been tested.

## Save format

Each map owns a `ReserveData` object, serialized by the game's native Scribe system. Rows use stable definition names rather than translated labels or list positions. Unknown rows remain in the save if their definition is temporarily absent. Missing lists are repaired on load; mismatched histories are cleared, and histories longer than 48 samples are trimmed.

UI edit buffers are keyed by definition name so sorting a shortage to the top does not transfer its text field to another resource. Reopening the tab rebuilds those temporary buffers from saved values.

## History semantics

A scheduled scan records the actual game tick and item count. Duplicate ticks replace a sample; a regressing clock resets the series. The graph spaces points using elapsed ticks. The displayed net rate uses the first and last retained observations, not an assumed number of hours. Arithmetic uses wider intermediate values to avoid integer overflow.

Changing the forbidden-stock policy can change the measured population. The history intentionally preserves those observations rather than pretending that a policy change was consumption. Read it as observed stock under the settings used at each sample.

## Opt-in fixture

The integration fixture requires both `-SupplyWatchValidate` and a marker inside the selected save profile. It creates and destroys test steel stacks and writes a test save, so it must only run in the disposable isolated profile. A static guard prevents repeating the fixture when loading another game in the same process. Normal players do not need this flag or the development scripts.
