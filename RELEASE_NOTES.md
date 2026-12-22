# Simple Tower Defense v2.1.0

An environmental and battlefield expansion for Simple Tower Defense, with improved map creation, tower balance and release verification.

## Highlights

- Ten built-in battlefields: the original five plus Mosswood Trail, Dune Corridor, Frostline Pass, Ashen Divide and Ember Bastion.
- Five environmental themes: Grasslands, Woodlands, Desert, Frozen Highlands and Volcanic Wasteland.
- 32 new terrain textures and 15 original decorative sprites, with deterministic scenery and cosmetic ambient particles.
- Fifty additional configured Classic/Campaign waves, including dual-route and triple-route battlefields.
- Ten-stage Campaign with sequential progression; tower unlock requirements and previous achievements are preserved.
- Updated two-column level selector and paginated battlefield records.
- Interactive map-editor theme selection, artwork/grid preview, route controls and immediate waypoint validation.
- Improved Cannon, Lightning, Sniper and Rapid tower damage; faster Cannon firing. Costs, specialization requirements and refunds are unchanged.
- Cached exact cardinal enemy rotations and tower range overlays, plus deterministic gameplay probes and a render benchmark.
- Expanded regression suite (472 automated cases), packaged smoke coverage and full release resource inventory verification.

Classic, Endless, Campaign, custom routes and waves, statistics, achievements and the original five battlefields remain available.

## Windows installation

Download `Simple_TowerDefense_v2.1.0_Windows_x64.zip` and `SHA256SUMS.txt` from this release. Compare the complete SHA-256 hash of the ZIP with the manifest before extracting. Extract the entire ZIP and open `SimpleTowerDefense/SimpleTowerDefense.exe`. Keep `_internal` beside the executable. Python is not required. The executable is unsigned; verify its origin before running.

Documentation and example maps/waves are included in the distribution. The example legacy saves are synthetic testing fixtures, not player data.

## Upgrading from v2.0.0 or earlier

Close the game and back up the entire `%LOCALAPPDATA%\SimpleTowerDefense` folder (or the directory selected by `SIMPLE_TOWER_DEFENSE_SAVE_DIR`) before updating. The existing schema-2 saves and supported schema-1 migration remain compatible. Existing maps, records and achievements retain their identifiers. Previously saved towers use the tuned combat statistics, while purchased levels, specializations, invested gold and refunds remain intact.

Campaign players who finished the original five stages can play stage six immediately. New themes and built-in maps are not supported by v2.0.0 and earlier; use an untouched pre-upgrade backup in a separate directory if downgrading. See README.md and docs/SAVE_MIGRATIONS.md for save recovery details.

## Balance changes

| Tower | Base damage | Base cooldown |
|---|---|---|
| Cannon | 45 → 55 | 1.8 → 1.5 seconds |
| Lightning | 35 → 42 | Unchanged |
| Sniper | 100 → 120 | Unchanged |
| Rapid | 12 → 15 | Unchanged |

Arrow, Frost and Mortar remain unchanged. Automated mixed-strategy probes completed all ten Easy, Normal and Hard Classic stages and all ten Normal Campaign stages. The Expert mixed probe completed six stages, and the Normal Endless probe completed 20 waves on Ember Bastion before reaching its test limit. These are fixed-strategy test observations, not guaranteed player outcomes. See docs/PHASE_8_6_BALANCE_REPORT.md for the full methodology and limitations.

## Known limitations

- Single-slot wave-boundary checkpoints; no mid-wave snapshots.
- The display scales a fixed logical viewport, so text gets smaller in small windows.
- Custom routes cannot cross or share tiles; custom waves apply to custom Classic maps.
- Editor ambience is a static preview, not a running simulation.
- No installer, automatic updater or cloud save synchronization; Windows x64 distribution only.
- Expert balance and Windows performance remain dependent on strategy and hardware.

Report reproducible issues through GitHub with the platform, game mode, map, wave and steps to reproduce. Do not attach private save data without reviewing it.
