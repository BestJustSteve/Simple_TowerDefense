# Simple Tower Defense

[![Continuous Integration](https://github.com/BestJustSteve/Simple_TowerDefense/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/BestJustSteve/Simple_TowerDefense/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Pygame](https://img.shields.io/badge/Pygame-2.6.1-green)
![Version](https://img.shields.io/badge/Version-2.1.0-orange)

A modular 2D tower defense strategy game built with Python and Pygame. Defend a battlefield, purchase and upgrade towers, and survive configured waves in Classic mode, keep defending in Endless mode, or unlock stages and towers in Campaign mode. The project emphasizes configuration-driven mechanics, object-oriented design, and automated testing.

## Development Status

- Latest published release: 2.1.0
- Development target: 2.2.0
- Milestone: Phase 9.5 — Difficulty modifiers and challenge modes
- Status: In development. Package and Windows release metadata stay at 2.1.0 until release preparation; do not publish development builds under that tag.

## Features

- Seven optional challenge modifiers with 127 non-empty combinations, independent Classic and Endless personal bests, a challenge configuration menu, and validated checkpoint restoration.

- Six directional tower synergies, automatic proximity-based linking, bounded non-stacking damage bonuses, receiver markers and selected-tower link details.

- Six player-controlled support powers, limited Command Points, simulation-time cooldowns, targeted Meteor Strike, and a dedicated support panel with keyboard shortcuts.

- Ten built-in battlefields, including five new themed maps with five independent ten-wave configurations, dual- and triple-route challenges, ten-stage Campaign progression and paged records.

- Original pixel-art terrain for four additional environments: 32 native 40×40 PNGs, with four ground and four road variants per theme.

- Configurable cosmetic environmental themes with themed terrain asset lookup, colored fallback rendering, theme-aware caches and backward-compatible custom-map identity.

- Schema-2 player-document storage, lazy backward-compatible migration, checksum validation, protected legacy originals, rolling backups and explicit recovery tooling.

- Adaptive ordered spatial queries, cached static battlefield terrain, single-target projectile fast path, optional frame diagnostics, repeatable benchmarks and read-only balance reporting.

- In-game custom wave editor: ordered enemy groups, adjustable spawn intervals, wave duplication, import/export and preview of enemy counts and spawn duration.

- Custom battlefields with up to four independent enemy routes, round-robin spawning, route-aware targeting, and multi-route editing.

- Three boss archetypes with a dedicated health/phase HUD, irreversible health thresholds for Aegis and Tempest, and bounded Endless boss rotations.

- Two new enemy archetypes: Bulwark heavy-hit resistance and Specter deterministic evasion, available via custom waves and late Endless encounters.

- Four original deterministic late-wave enemy abilities: Guard shields, Tank slow resistance, Healer self-regeneration and Boss enrage.

- Fourteen optional endgame tower specializations: two mutually exclusive upgrade paths per tower, with hover previews, persistent checkpoint state and tracked upgrade spending.

- Resizable window, aspect-ratio-preserving fullscreen and selectable window resolutions.
- Resolution-independent input for gameplay, menus, the map editor and statistics dashboard, with persistent display preferences.

- Refreshed original pixel artwork for meadow and dirt terrain, route endpoints, all seven tower bases and turrets, and the original six enemy types, plus four new original sprites.
- Cached route shoulders, translucent contact shadows and three-state button styling shared by the battlefield and standard menus.

- Seventeen persistent achievements, lifetime and per-tower statistics, and paged custom-map records.

- Integrated waypoint-based custom map editor, local map library and JSON import/export.

- Tile-based battlefield with JSON-defined paths and waypoint navigation.
- Seven tower types with configurable costs, damage, range, cooldowns and special effects.
- Ten enemy types with configurable health, movement, rewards, armor and healing.
- Mouse-based purchasing, placement validation and range previews.
- Five selectable targeting priorities and homing projectiles.
- Splash damage, slowing, chain damage and long-range attacks.
- Three tower levels, optional level-three specializations, upgrade costs and partial refunds when selling.
- Gold rewards, player lives, ten default Classic waves, optional custom Classic waves and generated Endless waves.
- Victory and defeat conditions.
- GitHub Actions, Ruff, Pytest, coverage reporting and Dependabot.

- Main menu, level selection, pause/resume, restart and result menus.
- Ten battlefields, 1×/2×/3× simulation speed and an FPS display setting.

- Original pixel-art terrain, seven tower bases and rotating turrets, and ten enemy sprites.
- Cached PNG loading and geometric fallback when artwork is unavailable.

- Movement-based sprite bobbing, turret recoil, projectile trails, impact particles, splash rings, lightning arcs, frost rings, floating damage and gold rewards.

- Original sound effects, looping menu and battle music, result jingles and persistent volume controls.
- Single-slot checkpoints, automatic saves, persistent preferences and per-level records.

## Environmental Themes (Phases 8.1–8.2)

The battlefield now resolves an optional top-level JSON `theme` identifier through a centralized, immutable Python registry. Themes are cosmetic: theme selection itself does not alter tile dimensions, paths, tower placement, enemy stats, economy or wave definitions. The five original built-in battlefields retain their original Grasslands artwork; Phase 8.3 adds five themed stages with independent layouts and wave files.

| Theme ID | Environment | Terrain artwork |
|---|---|---|
| `grasslands` | Grasslands | Original terrain PNGs |
| `woodlands` | Woodlands | Moss, leaf litter and packed woodland earth |
| `desert` | Desert | Wind-shaped sand and weathered sandstone |
| `frozen_highlands` | Frozen Highlands | Snow, frost and blue ice |
| `volcanic_wasteland` | Volcanic Wasteland | Basalt chips, mineral flecks and scorched earth |

A missing `theme` defaults to Grasslands. Explicit unregistered IDs, nulls and other invalid values are rejected. Default Grasslands is omitted from canonical custom-map JSON, so adding or omitting the default does not change legacy content-derived filenames or checkpoint references. A non-default theme is saved in the canonical JSON and changes the map identifier; prior versions of the map remain in the library. Do not modify immutable saved maps in place.

The default theme continues to load `grass_0.png`–`grass_3.png` and `path_0.png`–`path_3.png`. Other themes use the same names prefixed by their registered ID, for example `desert_grass_0.png` and `desert_path_0.png`. Missing theme artwork intentionally uses the theme's solid ground, road and grid colors, not the Grasslands PNGs. Spawn/exit markers, tower and enemy artwork remain shared across themes. Road shoulder overlays use the theme's color and keep connected route edges open. The static terrain cache distinguishes themes even if the same board object is reused.

### Original environmental artwork (Phase 8.2)

All four additional themes now include four ground (the existing `grass` asset slot) and four road variants, for 32 new native 40×40 opaque PNGs. Low-contrast 20×20 logical pixel motifs are scaled by 2 using nearest-neighbor sampling. The textures have no gameplay effects or blocked tiles; decorative scene objects and ambient effects are included in Phase 8.4. The original Grasslands textures, spawn/exit markers, enemy sprites and tower sprites are unmodified. Shared spawn and exit tiles retain their existing artwork.

The images are created from deterministic palettes and small pixel motifs using an original standard-library-only generator. Their checked-in pixels are verified in tests. No generator is run at game startup and no new dependency is required. To regenerate only the 32 theme assets:

```powershell
python tools/generate_theme_artwork.py
```

The existing texture and terrain caches select variants automatically. Missing individual files fall back to theme colors. Source and frozen release smoke testing explicitly requires all 32 textures and renders each theme, so an accidentally omitted file cannot silently pass the release smoke check. Phase 8.5 adds interactive theme selection and a live artwork preview in the editor.

### Try the five theme examples

The `examples/themes/` folder contains five importable custom maps with identical route geometry, starting resources and two sample Classic waves. They are demonstration maps, not additional built-in campaign stages. Use an isolated save directory to avoid replacing a normal single-slot checkpoint:

```powershell
$previousSaveDir = $env:SIMPLE_TOWER_DEFENSE_SAVE_DIR
$env:SIMPLE_TOWER_DEFENSE_SAVE_DIR = Join-Path $env:TEMP ("STD-ThemeTest-" + [guid]::NewGuid())
$inbox = Join-Path $env:SIMPLE_TOWER_DEFENSE_SAVE_DIR "map_imports"
New-Item -ItemType Directory -Path $inbox -Force
Copy-Item .\examples\themes\*.json $inbox
python main.py
```

Open the map editor, choose Import JSON files and then Next saved map. The editor retains the imported theme when loading, saving and playing, and displays its artwork and name in the preview. Choose Play Classic to inspect the battlefield; complete the two waves or save and resume at a wave boundary. Cycle through the remaining examples. Close the game before restoring the prior environment variable:

```powershell
if ($null -eq $previousSaveDir) {
    Remove-Item Env:\SIMPLE_TOWER_DEFENSE_SAVE_DIR
} else {
    $env:SIMPLE_TOWER_DEFENSE_SAVE_DIR = $previousSaveDir
}
```

New themed artwork is included in Phase 8.2 and five additional built-in maps are included in Phase 8.3; Phase 8.5 adds an interactive in-editor theme selector and full artwork preview. JSON-driven theme selection remains supported. The save schema remains 2. Existing v2.0.0 custom-map hashes and built-in progress remain compatible; non-default-themed custom-map revisions require the newer game, since older releases do not recognize theme metadata.

## Battlefield Expansion (Phase 8.3)

The original five built-in battlefields and their wave definitions are unchanged. Five additional built-in stages use the environmental art from Phase 8.2. Start via **New Game > Classic**, **Endless** or **Campaign**. Classic and Endless permit immediate access to all ten maps. Campaign retains sequential unlocks, including the new stages after Switchback.

| Stage | Battlefield | Theme | Routes | Normal starting gold | Normal lives |
|---|---|---|---:|---:|---:|
| 6 | Mosswood Trail | Woodlands | 1 | 300 | 20 |
| 7 | Dune Corridor | Desert | 2 | 350 | 24 |
| 8 | Frostline Pass | Frozen Highlands | 1 | 300 | 20 |
| 9 | Ashen Divide | Volcanic Wasteland | 2 | 400 | 24 |
| 10 | Ember Bastion | Volcanic Wasteland | 3 | 450 | 30 |

All routes remain tile-disjoint, orthogonal and build-blocking. The dual- and triple-route stages use the existing round-robin spawning and distance-aware targeting system. Each new stage has ten hand-configured Classic/Campaign waves, with an individual final boss and differentiated enemy compositions (runner-heavy Frostline Pass, armored Ashen Divide, and multi-lane Ember Bastion). Starting gold and lives are adjusted per map; difficulty multipliers and enemy/tower baseline stats are unchanged. These are initial proposed balance values and are not yet rated through full manual playthroughs. Endless continues using deterministic generated waves rather than the new finite wave sequences.

Ten stage buttons fit in a two-column level selector with one Back button. The locked Campaign stages are visibly disabled and cannot start. The built-in Records screen displays five maps per page, with Previous/Next buttons and Left/Right keyboard navigation; the selected mode can be cycled without changing the current page. All four difficulty records are displayed on each page.

The same schema-2 checkpoint and record keys are used. The original five stages keep their IDs and wave files, and previously earned stars, XP, achievements and tower unlocks are retained. A player who cleared the original Campaign can immediately play stage 6; stage 7 unlocks after a victory on stage 6. The two existing achievements for the original five stages and fifteen stars keep their original requirements, even as total Campaign stars rise to thirty. New-stage Endless records qualify for the existing survival achievements. Older versions cannot resume checkpoints referring to the new built-in map files; keep pre-upgrade backups if downgrading.

## Environmental Decorations (Phase 8.4)

Each of the five environmental themes contains three original transparent 40×40 pixel-art scenery sprites:

| Theme | Decorative artwork | Ambient particles |
|---|---|---|
| Grasslands | Shrubs, stones, flowers | Pollen |
| Woodlands | Pines, fallen logs, mushrooms | Floating motes |
| Desert | Cacti, sandstone, dry scrub | Windblown sand |
| Frozen Highlands | Snow-covered pines, ice, snowy rocks | Snowflakes |
| Volcanic Wasteland | Obsidian, scorched trees, glowing cracks | Embers |

Scenery is cosmetic and placed deterministically using a private random generator seeded from theme, dimensions and route tiles. Up to one eighth of buildable tiles (maximum 52) receive a decoration. All routes, spawn/exit tiles, placement rules, enemy targeting and economy remain unchanged. A tower placed on a decorated tile hides that decoration; selling the tower makes it visible again. Missing decoration artwork is skipped without affecting gameplay.

The environment is initialized on level reset and checkpoint restoration, so the same battlefield geometry and theme produce the same scenery regardless of difficulty or mode. Identically shaped maps with the same theme share a layout. Ambient particles are bounded to 24 per environment and use reusable small alpha surfaces. They advance once per real gameplay frame, independent of combat speed, and freeze in menus and on pause. Their animation phase starts over on reset or resume rather than being saved. They are drawn below towers, enemies, projectiles, range indicators and placement previews, inside the battlefield only. The static terrain cache remains independent of the dynamic scenery layer.

All ten built-in maps and themed custom maps receive decorations automatically. No JSON fields, save-schema changes, dependencies or balance values are introduced. Phase 8.5 adds a cached artwork preview with deterministic scenery to the editor. Scenery and ambient effects are always enabled in this phase.

The checked-in artwork can be regenerated with the existing Pygame dependency:

```powershell
python tools/generate_decoration_artwork.py
```

The generator writes only the fifteen new decoration PNGs. Release smoke testing requires each decoration file and validates deterministic layout through themed checkpoint restoration.

## Custom Map Editor Enhancements (Phase 8.5)

The editor now opens in Artwork view, with the same terrain textures, route shoulders, spawn/exit artwork and deterministic decorative scenery used in gameplay. A static ambient snapshot is included; the editor does not run combat or ambient animation. Preview rendering works for unfinished routes, including an entirely empty draft, without writing temporary map files or starting a run.

| Control | Action |
|---|---|
| Theme button / T | Cycle through Grasslands, Woodlands, Desert, Frozen Highlands and Volcanic Wasteland |
| View button / V | Toggle Artwork and Grid views; both are editable |
| Numbered route buttons / Tab | Select the active route |
| Add (N) | Add a new route (up to four) |
| Remove (Del) | Remove active route, or clear it when it is the only route |
| Left click | Add a waypoint; hovered tile shows green for valid or red for invalid |
| Right click / Undo waypoint | Remove the last waypoint |
| Clear route | Remove the active route's waypoints |
| W | Open the existing wave editor |

Theme changes update artwork and scenery immediately without modifying route geometry, resources, difficulty or wave definitions. The original theme is preserved when loading a saved map. Saving a changed theme creates a different content-addressed revision; cycling back to the original theme and saving unchanged geometry/waves reuses the original identifier. Explicit Grasslands is still omitted from canonical JSON, preserving legacy map hashes. The artwork/grid choice is editor-only and is not saved.

The editor rejects diagonal, duplicate, self-crossing, retraced and inter-route overlapping segments immediately, including shared spawns. Incomplete routes are allowed while editing; the readiness indicator reports whether all routes reach the right edge. Full validation still takes place on Save or Play. Editing overlays distinguish the active route from other routes and are drawn above scenery; changing the selected route, map name or resources does not rebuild the cached background. The background rebuilds only when route geometry, theme or view changes. Keyboard theme/view shortcuts are ignored while renaming or editing waves.

The bottom of the sidebar still provides Save, Next saved map, Import, difficulty, Play Classic, Play Endless and Main menu. Classic/Endless custom runs retain the existing checkpoint and record logic. No new save fields, dependencies, gameplay changes or changes to custom wave format are required. The release launcher cycles and renders all five themes in both editor views before starting themed custom runs and checks that their scenery matches the editor preview.

## Balance, Performance and Compatibility (Phase 8.6)

The final pre-release balance review uses actual fixed-step gameplay probes and nominal tower throughput calculations. Four tower roles receive targeted improvements: Cannon damage 45 → 55 and cooldown 1.8 → 1.5 seconds, Lightning damage 35 → 42, Sniper damage 100 → 120, and Rapid damage 12 → 15. Arrow, Frost and Mortar are unchanged. Purchase prices, upgrades, specialization multipliers, sell refunds, enemy stats, map resources, difficulty profiles, waves and Endless scaling are unchanged. Previously saved towers receive the tuned combat stats while preserving their invested gold and specialization.

A controlled mixed-tower Expert Classic probe improved from zero to six victories across ten stages. The Normal mixed probe won all ten before and after tuning. Final Easy, Normal and Hard Classic probes each won all ten, Normal Campaign completed the ten sequential stages, and the Normal Ember Bastion Endless probe reached wave limit 20 with 25/30 lives. Expert mixed failures remain on Switchback, Dune Corridor, Ashen Divide and Ember Bastion. These are fixed-strategy automated observations, not proof of optimal play, a promise of win rates or a substitute for human playtesting.

Performance refinements cache exact cardinal enemy sprite rotations (32 entries) and translucent range overlays (eight entries) without changing pixels. Target acquisition hoists the squared-range calculation outside the per-enemy filter while preserving target order and tie-breaking. An alternating same-scene dummy-display benchmark with 250 enemies and 100 towers measured a modest lower mean render time; hardware-dependent Windows FPS remains unverified.

For the complete results, tuning rationale, limitations and reproduction instructions, see [Phase 8.6 balance and performance report](docs/PHASE_8_6_BALANCE_REPORT.md).

```powershell
python tools/playtest_balance.py --strategy mixed
python tools/playtest_balance.py --difficulty Expert --strategy mixed
python tools/playtest_balance.py --mode Campaign
python tools/playtest_balance.py --mode Endless --level 10 --waves 20
python tools/benchmark_render.py --enemies 250 --towers 100 --frames 120
```

The gameplay probes and render benchmark use dummy SDL drivers and isolated temporary player storage. No normal saves are touched. The benchmark alternates cached and uncached rendering on an identical scene, not a full simulation. No new dependencies, save fields or schema changes are introduced.

## Graphical Overhaul (Phase 7.2)

Phase 7.2 replaces the existing 30 gameplay PNGs in place, preserving their names and native dimensions (40×40 terrain/tower art and 32×32 enemies). The application icon and audio files are unchanged. The original muted meadow, packed-earth route and metal turret artwork uses distinct accent colors and silhouettes to make unit classes easier to identify.

Exposed road edges are shaded; connected road tiles remain open, including the map entry and exit. Towers and enemies receive cached translucent contact shadows. Turret rotation, recoil, walking bob, existing health bars, range indicators and combat effects are retained. If sprites cannot load, the existing geometric entity fallback and map colors are still available.

Buttons using the shared `Game.draw_button` API have distinct normal, selected and disabled colors. Button coordinates, labels, keyboard shortcuts, menu navigation and click handling are unchanged. Long text is clipped to its button instead of overflowing. The custom map editor and statistics screen retain their own existing layouts, which now scale with the rest of the game in Phase 7.3. No new save fields, dependencies, tower or enemy types, or gameplay balance changes are introduced.

## Responsive UI and Display Settings (Phase 7.3)

The game renders to a fixed logical 1280×720 canvas. The display controller scales that canvas to the largest centered viewport that fits the actual window while preserving its 16:9 aspect ratio. Non-16:9 windows have black bars; clicks in those bars are ignored. The battlefield remains 26×16 tiles and all positions, tower ranges, paths, HUD layout and simulation rules remain in logical coordinates. This is whole-frame scaling, not independent widget reflow or higher-resolution sprite artwork.

From **Settings**, click **Display** to toggle between Windowed and Fullscreen, or click **Resolution** to cycle window sizes. F11 and F10 provide the same actions on any screen. Fullscreen uses the desktop display mode. Switching back restores the remembered window size; using F10 in fullscreen returns to windowed mode. Drag the window edges to choose a custom size. Window-size presets are 960×540, 1280×720, 1600×900 and 1920×1080; oversized requests are fitted to the primary desktop and duplicates are removed. The Settings menu uses compact button spacing to accommodate the additional controls.

Mouse events and hover positions are converted from physical window coordinates to logical game coordinates. Existing handlers receive the same coordinate system they used before Phase 7.3. The renderer presents the battlefield, editor and statistics dashboard through the same display controller.

Phase 7.3 added an optional `display` object containing `window_size` and `fullscreen`. Older or invalid display preferences fall back to defaults. Windowed dimensions are saved on normal exit or when settings are saved. If a requested display mode is rejected by SDL, the controller attempts to restore the previous mode and indicates the failure in Settings. The headless dummy display driver intentionally ignores saved fullscreen preferences for smoke tests. No checkpoint schema change or new dependency is required.

Small windows scale text down, and some desktop configurations may cap the available window sizes. Native multi-monitor placement, independent HUD reflow and high-resolution sprites are outside this milestone. Test fullscreen and window resizing on real Windows hardware before merging.

## Achievements and Statistics

Select **Statistics / Achievements** from the main menu. Use Previous/Next, Left/Right arrow keys, or Escape to return to the main menu. Pages show lifetime counters, statistics for each of the seven tower types, achievement progress, and custom-map records (including difficulty, mode, best waves, kills, winning gold and a short map revision identifier). The original Records screen continues to show built-in maps.

Statistics are recorded during play and included in successful wave-boundary checkpoints. Lifetime totals are committed only when a run ends in victory or defeat. Leaving or restarting an unfinished run does not add it to lifetime totals; continuing restores the saved counters. Damage measures actual enemy health removed by projectiles after armor and overkill, including splash and chain hits. Shots count fired projectiles, not hits. Gold earned includes kill rewards, wave bonuses and tower sale refunds; gold spent includes successful purchases and upgrades. Starting gold is not earned gold. Totals count all game modes, including custom maps. There is no global leaderboard or anti-cheat system.

The `statistics.json` file originally used schema version 1; Phase 7.9 migrates it to schema 2 using the shared atomic storage mechanism. Completed v1.5.0 run IDs are retained to prevent aggregating the same run twice; the ID ledger grows with completed runs. This file is separate from the existing records file: if statistics saving fails, the previous checkpoint is retained and a message is shown. If statistics.json is unreadable, it is not automatically overwritten; back it up and repair it or deliberately reset it. Back up the entire local save directory when upgrading. Existing checkpoints without statistics fields restore normally with fresh counters. Historical cumulative counts cannot be reconstructed from best scores, so they are not backfilled. Existing built-in Endless and Campaign records and saved custom maps can unlock relevant achievements when the dashboard is opened. Once an achievement is saved it remains unlocked even if a qualifying custom map is removed.

| Achievement | Requirement |
|---|---|
| First Battle | Finish one run |
| Defender | Win one run |
| Enemy Hunter | Defeat 100 enemies |
| Veteran Defender | Defeat 1,000 enemies |
| Heavy Hitter | Deal 10,000 actual damage |
| Builder | Build 25 towers |
| Engineer | Upgrade 20 towers |
| Strategic Retreat | Sell 10 towers |
| Treasurer | Earn 10,000 gold |
| Investor | Spend 10,000 gold |
| Survivor | Complete 10 Endless waves on a built-in map |
| Against the Odds | Complete 25 Endless waves on a built-in map |
| First Step | Complete one Campaign stage |
| Conqueror | Complete the original five Campaign stages |
| Perfect Campaign | Earn all 15 stars on the original five Campaign stages |
| Cartographer | Save or import a valid custom map |
| Playtester | Finish a custom-map run |

New achievement notices appear on the result screen, in the editor after saving/importing, or when the statistics dashboard detects a previously qualifying record. The dashboard shows all unlocked achievements. Achievements do not change combat power or Campaign progression.

## Custom Map Editor

Open **Map Editor** from the main menu. Click a tile on the left edge, then successive waypoints in the same row or column, finishing on the right edge. Grass fills all unused tiles. Right-click or use Undo waypoint to remove the latest point. Clear route removes all waypoints on the active route. Press N to add a route, Tab to switch routes, and Delete to remove the active route (clears it if only one remains). Rename accepts text input (Enter or Escape finishes editing). Gold and Lives buttons cycle starting resources. Difficulty cycles through Easy, Normal, Hard and Expert. Save map validates and saves the design; Next saved map cycles through the local library. Play Classic and Play Endless save the design and start a normal single-slot run, replacing any previous checkpoint. Escape or Main menu returns to the menu; unsaved drafts are retained only for the current application session.

Maps are 26 by 16 tiles with 40-pixel tiles. Each map supports one to four routes. Each route must start on the left edge, exit on the right edge, and consist of continuous orthogonal segments. Routes cannot repeat, cross or share tiles. Names contain 1–32 printable characters, starting gold is 50–10,000 and starting lives are 2–100 before difficulty multipliers. Validation occurs on save, import and checkpoint restoration. Classic custom maps use the original ten-wave configuration by default or optional embedded custom waves; Endless uses dynamic waves. Campaign is reserved for built-in stages.

On Windows, custom maps are stored in `%LOCALAPPDATA%\SimpleTowerDefense\custom_maps`. Saved maps have content-derived filenames, so an edited version is saved separately and old checkpoints can still refer to the original. Do not rename or edit saved files in place. To export, copy a JSON file from that folder. To import, place JSON files in `%LOCALAPPDATA%\SimpleTowerDefense\map_imports` and click Import JSON files in the editor. The import button creates the inbox if needed; imported files are left in the inbox and identical maps are deduplicated. Next saved map loads the imported map. On other platforms, these subdirectories are inside the existing save directory. Custom map records are stored independently in records.json and displayed in the Statistics / Achievements dashboard; the original Records screen displays built-in maps only. Removing a custom map file prevents restoration of checkpoints that reference it. Back up the entire save directory to preserve maps and progress.

Example import file:

```json
{"name":"River Crossing","columns":26,"rows":16,"tile_size":40,"starting_gold":250,"starting_lives":20,"path":[[0,3],[8,3],[8,12],[25,12]]}
```

### Multiple enemy paths (Phase 7.6)

The optional JSON field `additional_paths` contains up to three additional waypoint lists. The original `path` remains the primary route. For example:

```json
{
  "name": "Twin Crossing",
  "columns": 26,
  "rows": 16,
  "tile_size": 40,
  "starting_gold": 250,
  "starting_lives": 20,
  "path": [[0, 3], [8, 3], [8, 6], [25, 6]],
  "additional_paths": [
    [[0, 12], [16, 12], [16, 9], [25, 9]]
  ]
}
```

A ready-to-import copy lives in `examples/Twin_Crossing.json`. Copy it into the import inbox and load it using Next saved map. In the editor, inactive routes are muted while the active route uses the primary editing colors. All routes display spawn and exit markers in gameplay and block tower placement.

Each wave starts its route rotation at the primary route. Enemies spawn in configured order, assigned round-robin to routes. Wave sizes, intervals, rewards and resources are unchanged. First and Last targeting use the remaining physical route distance rather than waypoint index; other targeting priorities are unchanged. Classic defaults, Endless and the five original built-in maps retain their existing wave definitions; custom Classic maps can optionally define waves in Phase 7.7. Campaign remains limited to built-in maps.

Legacy single-route JSON, content identifiers and checkpoints are retained. Additional routes are included in the custom map content identifier; editing them creates a new map, not an overwrite. No checkpoint schema change is required. Back up your saves before moving between releases; older releases do not support multiple routes.

### Custom Wave Editor (Phase 7.7)

From Map Editor, click **W: Wave editor** or press W when not renaming. The modal opens on the same logical canvas. Switch between the original Classic wave sequence and a custom sequence. New custom waves start with five Grunts at a 0.75-second interval; Copy original waves copies the existing ten-wave definition for editing. Add, duplicate, navigate and remove waves; add, remove, reorder and change enemy groups. Click a group or use Previous/Next, choose the enemy type and adjust the count. Adjust the spawn interval in 0.1-second steps. Apply and return updates the current map draft; Cancel or Escape discards changes made within this modal. Save map persists the draft as a content-addressed map. Play Classic saves the map and starts a run.

Each wave supports 1–12 ordered groups and 1–250 total enemies. A custom sequence contains 1–30 waves, with an interval of 0.1–10 seconds per wave. All ten enemy types are supported: Grunt, Runner, Tank, Healer, Boss, Guard, Bulwark, Specter, Aegis and Tempest. Validation rejects invalid types, nonfinite intervals, noninteger counts, empty sequences and oversized files. Group order defines the queue; multiple routes still receive enemies round-robin across groups. Difficulty modifiers, normal rewards and enemy ability unlock thresholds remain in effect. Custom waves need not end in a boss. Preview shows the total enemies, selected-wave count and nominal first-to-last spawn span before difficulty scaling; it is not a difficulty prediction.

The map's optional `waves` field is an array using the existing wave configuration structure:

```json
"waves": [
  {"interval": 1.2, "groups": [{"enemy": "grunt", "count": 8}]},
  {"interval": 0.9, "groups": [
    {"enemy": "runner", "count": 6},
    {"enemy": "guard", "count": 4}
  ]},
  {"interval": 1.0, "groups": [
    {"enemy": "tank", "count": 4},
    {"enemy": "boss", "count": 1}
  ]}
]
```

A complete example map is provided in `examples/Twin_Crossing_Challenge.json`. Import it through the existing map import inbox. A standalone array is provided in `examples/waves.json`. Copy the standalone file to `%LOCALAPPDATA%/SimpleTowerDefense/wave_imports/waves.json` on Windows, then choose Import waves.json inside the wave editor. The folder is created when import is attempted. Export waves creates a content-addressed JSON file in `wave_exports` under the existing save directory. Import expects the exact name waves.json; rename an exported copy when reimporting. Exports include the current modal draft, even before Apply.

Custom sequences are used only for Classic custom maps. Endless ignores the embedded sequence and remains generated; Campaign and built-in Classic runs are unchanged. Custom Classic victory occurs after the configured last wave. Checkpoints use the same schema and content-addressed map identifier, with wave bounds validated from the chosen map. Older map identifiers remain unchanged when no waves field exists. Editing waves intentionally creates a separate map identifier and records. Older game versions cannot restore maps with embedded custom waves; back up your data before downgrading. No new dependency or top-level checkpoint field is introduced.

## Download and Play (Windows x64)

For v2.1.0 after publication, obtain `Simple_TowerDefense_v2.1.0_Windows_x64.zip` and `SHA256SUMS.txt` from the [GitHub Releases page](https://github.com/BestJustSteve/Simple_TowerDefense/releases). No Python installation is required. Extract the entire ZIP, open the `SimpleTowerDefense` folder, and double-click `SimpleTowerDefense.exe`. Keep `_internal` alongside the executable. The executable is unsigned; Windows may show a reputation warning. Verify the origin and checksum before running.

From PowerShell in the download directory:

```powershell
Get-FileHash .\Simple_TowerDefense_v2.1.0_Windows_x64.zip -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

Compare the complete hash values (case-insensitive). A matching hash detects corruption relative to the published checksum; it is not a digital signature. Existing local saves remain outside the application folder. Close the game and back up your entire save directory before upgrading. v2.0.0 schema-2 saves and supported legacy schema-1 migrations remain readable. Previously saved towers use the newly tuned combat stats without changing their purchase investment. Maps and checkpoints using new themes or stages may not be readable in older versions; use an untouched pre-upgrade backup when downgrading.

## Installation from Source

Prerequisites: Python 3.12, Git, and optionally Visual Studio Code.

```powershell
git clone https://github.com/BestJustSteve/Simple_TowerDefense.git
cd Simple_TowerDefense
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

If virtual environment creation stalls during pip setup, remove the incomplete `.venv` directory and run:

```powershell
python -m venv .venv --without-pip
.\.venv\Scripts\Activate.ps1
python -m ensurepip --upgrade
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Running the Game

From the repository root:

```powershell
python main.py
```

## How to Play

Choose New Game, select a mode and battlefield, then choose a difficulty. Normal starts with 250 gold and 20 lives. Select a tower in the sidebar, then click an available grass tile. Green outlines indicate valid placements; red outlines indicate invalid placements or insufficient gold. Right-click to leave construction mode. Select an existing tower to inspect, upgrade or sell it. At level 3, the Upgrade button offers two specialization choices; hover to preview the modified statistics. Start each wave using Space or the Start Wave button. Enemies that escape cost one life; defeated enemies award gold. Complete all ten waves with at least one life remaining to win.

## Campaign Progression

Campaign is a separate ten-stage mode using map-specific ten-wave encounters on any difficulty. Begin on The First Stand with Arrow, Cannon and Frost towers. A victory on any difficulty unlocks the next stage, and the first four victories also unlock their corresponding towers for subsequent Campaign runs. Classic and Endless remain unrestricted.

| Stage | Battlefield | Victory reward |
|---|---|---|
| 1 | The First Stand | Crossroads and Rapid Tower |
| 2 | Crossroads | Serpentine and Lightning Tower |
| 3 | Serpentine | Citadel and Sniper Tower |
| 4 | Citadel | Switchback and Mortar Tower |
| 5 | Switchback | Mosswood Trail |
| 6 | Mosswood Trail | Dune Corridor |
| 7 | Dune Corridor | Frostline Pass |
| 8 | Frostline Pass | Ashen Divide |
| 9 | Ashen Divide | Ember Bastion |
| 10 | Ember Bastion | Expanded Campaign completion |

Stars: one for victory with fewer than half of starting lives, two for victory with at least half, three for victory with all starting lives. Only the highest rating per map across difficulties contributes XP: 100 XP per star, with player level `1 + XP // 200`. Maximum XP is 3,000 and maximum player level is 16. The original five-stage maximum of 1,500 XP and level 8 is preserved as the first five stages of progression. Replays improve ratings but cannot farm XP. Defeat awards no stars. Unlocks are shared across Campaign difficulties and remain available when replaying earlier stages.

New Game > Campaign opens the campaign map (level selection with locks, ratings and a progression summary). Locked stages cannot be selected. Locked towers remain visible but cannot be purchased. Victory returns a Campaign map option and displays the updated progression summary. Records cycles among all three modes; Campaign displays best stars per difficulty. Progression is derived from Campaign entries in `records.json`, using `:Campaign` record keys and an optional `stars` field. There is no separate account database or new save file. Campaign checkpoints use the existing `game_mode` field; restore validates stage and tower eligibility. Older saves remain Classic or Endless. All modes still share one checkpoint slot. Back up player records and checkpoints before downgrading.

## Game Modes

Built-in Classic uses ten-wave, map-specific encounters (the five original sequences are unchanged); custom Classic maps may use a custom sequence. Endless generates waves on demand on any battlefield and ends when lives run out (a technical wave-number limit of one billion also applies). Bosses appear every fifth wave. Aegis replaces the final standard boss on waves 15 and 25; Tempest on wave 20. From wave 30 onward, each boss wave ends with both new bosses. Total boss count remains capped at five. Guards unlock at wave 3, Tanks at wave 4, Healers at wave 6, and Runners at wave 2. Enemy health is multiplied by `1 + 0.12 * (wave - 1)` after difficulty scaling. Base spawn interval decreases from 1.5 seconds by 0.045 seconds per wave to a minimum of 0.35 seconds, before difficulty scaling. Starting at wave 11, Bulwarks replace up to 10 Guards, one additional replacement per wave. Starting at wave 14, Specters replace up to 12 Runners in the same manner. Counts and spawn intervals are unchanged from v2.1.0. Enemy counts are capped at 157 per wave for bounded memory use; health continues to increase. Existing wave bonuses apply to both modes. Endless records count completed waves, not the wave where defeat occurred. Classic records retain their original keys; Endless keys append `:Endless`. All three modes share a single checkpoint slot. No balance guarantee is made.

## Controls

| Input | Action |
|---|---|
| 1–7 | Select Arrow, Cannon, Frost, Lightning, Sniper, Rapid or Mortar |
| Left mouse | Place a tower, inspect an existing tower or activate a button |
| Right mouse / C | Clear tower selection (right mouse also cancels Meteor targeting) |
| B | Toggle the support powers panel |
| Q | Arm or cancel Meteor Strike; click a battlefield target |
| W | Global Freeze |
| E | Emergency Repairs |
| R | Overcharge |
| A | Reinforcements |
| D | Time Warp |
| U | Upgrade selected tower to level 2 or 3 |
| Y | Choose the selected level-3 tower’s power specialization |
| H | Choose the selected level-3 tower’s utility specialization |
| S | Sell selected tower |
| T | Cycle selected tower targeting priority |
| Space | Start wave |
| P / Escape | Pause or resume; return from menus |
| F | Cycle simulation speed (1x, 2x, 3x) |
| F10 | Cycle window resolution (returns to windowed mode) |
| F11 | Toggle fullscreen |
| Drag window edge | Resize the window |
| Window close / Main menu Quit | Exit |

## Player Abilities and Battlefield Support (Phase 9.3)

Press B or click the B/CP button in the sidebar to alternate between building towers and the support panel. The wave remains active when switching panels. The six shortcut keys open the support panel and request their ability. Press 1–7 to return to tower building. An armed Meteor displays a 90-pixel aiming circle; left-click within the battlefield to cast and right-click, Q or B to cancel. Closing the panel, cancellation or an empty/invalid target does not spend points.

Each run starts with 4 Command Points (CP), capped at 6. Completing a wave and advancing to another wave grants 2 CP. There is no passive recharge, no grant at defeat or final victory, and no conversion of gold into CP. A power can be cast only while an active wave is being simulated, with enough CP and a completed cooldown. Unavailable buttons indicate the restriction. The same initial pool and rules apply to Classic, Endless, Campaign and custom maps.

| Key | Power | CP | Cooldown (simulation seconds) | Effect |
|---|---|---:|---:|---|
| Q | Meteor Strike | 3 | 24 | 120 raw damage to every living, unescaped enemy within 90 logical pixels of target |
| W | Global Freeze | 2 | 18 | Existing enemies slowed by 85% for 2.5 seconds, subject to resistance |
| E | Emergency Repairs | 3 | 30 | Restore up to 2 lives, never above the starting life cap |
| R | Overcharge | 2 | 25 | Tower cooldown countdown runs at 1.5× for 6 seconds |
| A | Reinforcements | 2 | 30 | Grant 60 gold, bounded by the checkpoint gold limit |
| D | Time Warp | 2 | 25 | Enemy movement is multiplied by 0.65 for 6 seconds |

Meteor uses the existing post-armor damage path: shields, heavy-hit resistance, evasion, boss phase changes and enemy rewards work normally. Actual HP damage is added to total damage statistics, not attributed to a tower or counted as tower shots. Global Freeze applies the normal slow mechanic to enemies currently present; it does not affect enemies spawning after the cast. Time Warp instead applies to movement across the battlefield, including newly spawned enemies, and stacks multiplicatively with normal slowing. It does not slow the spawner, healing, regeneration, projectile travel, cooldowns or the game clock. Partial timed-effect frames use a weighted movement factor. Overcharge affects all towers, including ones built while it is active, without changing their saved upgrades, base firing interval or projectile damage. Its actual firing frequency is limited by the existing simulation step and targeting.

Repairs are unavailable at full lives; Overcharge requires a placed tower; Global Freeze requires an active enemy; Meteor requires a live target in its radius. Reinforcements count toward total gold earned, not tower spending. Repairs can improve remaining-life-based Campaign star ratings under the existing rules. Bosses at all difficulties still cost one life if they escape. Ability uses are not yet separate lifetime statistics or achievements.

Cooldowns and effect durations run in simulation time during active waves (at 1×/2×/3×), not in menus, while paused or between waves. They stop at a wave boundary; Overcharge and Time Warp end immediately, but remaining cooldowns carry into the next wave and are saved. The panel shows CP, costs, cooldowns and active duration. Gold tower rings indicate Overcharge and purple enemy rings indicate Time Warp. Existing sound effects are reused.

The schema-2 checkpoint gains an optional `support` object containing integer `points` and the six bounded numeric `cooldowns`. Legacy saves without it restore the default 4 CP and zero cooldowns; malformed new payloads are rejected before replacing the current run. No active effect or targeting state is saved because checkpoints remain wave-boundary only. Restart/new game initializes a fresh pool, not a carryover. Downgrading to v2.1.0 ignores support state; use a backup if returning to an older release.

These values are provisional initial balance choices. The support powers are optional, and automated tower-only strategies still operate without activating them. Phase 9.7 will evaluate costs, cooldowns, Campaign repair effects and overall balance.

## Menus and Settings

New Game opens mode selection; Continue restores the last checkpoint. Pause freezes simulation and allows resume, restart (with confirmation), settings or return to the main menu (ending the current run). The result screen offers replay, level selection and the main menu. Settings can toggle FPS display, master volume, music volume, effects volume, mute, display mode and window resolution across application sessions. Speed resets to 1x when starting or restarting a level.

## Saves and Progression

New Game opens mode selection, followed by the level selection menu. Choosing a mode, battlefield and difficulty or confirming a restart replaces the single checkpoint. The game automatically saves at the beginning of a new run and after each non-final completed wave. Pause and choose Save Checkpoint between waves to preserve recent construction, upgrades and sales. Continue restores the map, gold, lives, next wave, kill count and tower types, locations, levels, targeting priorities and optional specializations, plus difficulty and game mode. Older checkpoints default to Classic. Simulation speed resets to 1x. Active waves cannot be saved; exiting during combat resumes from the previous checkpoint. Completed or failed runs clear the checkpoint and update per-level records. Normal-mode victories are marked in level selection. Records lists all four difficulties separately and includes a Classic/Endless/Campaign selector.

Records track best completed wave count, kills and remaining gold on victory; these are independent bests, not a single combined score. Preferences store FPS visibility, master/music/effects volume, mute and optional display mode/window size. Preferences save when changed in the settings menu and at normal exit.

On Windows, files live in `%LOCALAPPDATA%\SimpleTowerDefense`; on Linux, `$XDG_DATA_HOME/SimpleTowerDefense` or `~/.local/share/SimpleTowerDefense`. Set `SIMPLE_TOWER_DEFENSE_SAVE_DIR` to override the location. Files are `checkpoint.json`, `preferences.json`, `records.json` and `statistics.json`. Phase 7.9 reads schema-1 saves and writes schema-2 checksummed envelopes using atomic file replacement. Invalid checkpoints are rejected without replacing the live battlefield. Saves are not stored in Git. There is no cloud synchronization or mid-wave serialization.

## Default Configuration

| Setting | Value |
|---|---|
| Logical resolution | 1280 × 720 |
| Display | Resizable window; 16:9 viewport; desktop fullscreen |
| Target FPS | 60 |
| Grid | 26 × 16 |
| Tile size | 40 pixels |
| Starting gold | 250 |
| Starting lives | 20 |
| Waves per map | 10 |
| Maps | 5 |

## Towers

| Tower | Cost | Damage | Range (px) | Cooldown (s) | Effect |
|---|---:|---:|---:|---:|---|
| Arrow | 50 | 25 | 120 | 0.8 | Single target |
| Cannon | 100 | 55 | 140 | 1.5 | 65 px splash |
| Frost | 150 | 15 | 130 | 1.0 | 45% slow for 2 seconds |
| Lightning | 200 | 42 | 150 | 1.2 | Up to 3 targets, 90 px chain distance |
| Sniper | 250 | 120 | 300 | 2.5 | Long-range single target |
| Rapid | 125 | 15 | 115 | 0.25 | Fast single target |
| Mortar | 225 | 65 | 230 | 2.8 | 90 px splash |

Tower upgrades are calculated from base statistics rather than compounded.

| Level | Damage | Range | Cooldown | Upgrade cost |
|---|---:|---:|---:|---|
| 1 | 100% | 100% | 100% | Base purchase |
| 2 | 150% | 110% | 90% | 75% of base cost, rounded up |
| 3 | 200% | 120% | 80% | 100% of base cost |

Damage rounds to the nearest integer, with halves rounded up. Selling returns 70% of total investment, rounded down. Special effect radii and durations do not increase with upgrades.

### Tower specializations (Phase 7.4)

After upgrading a tower to level 3, select one of two permanent specialization branches. Both cost 75% of the base purchase price, rounded up. Choosing a branch keeps the tower at level 3, adds the cost to total investment, and applies the specialization multipliers below to standard level-3 damage, range and cooldown. Hover over either button to preview the actual resulting stats; click the button or use Y (power) or H (utility). A tower cannot specialize twice or change branches without selling and rebuilding.

| Tower | Power branch (Y) | Utility branch (H) | Cost |
|---|---|---|---:|
| Arrow | Marksman: +35% damage, +10% range | Volley: +5% damage, −20% cooldown | 38 |
| Cannon | Siege: +40% damage | Barrage: +5% damage, −20% cooldown | 75 |
| Frost | Shatter: +35% damage | Reach: +25% range, −10% cooldown | 113 |
| Lightning | Surge: +30% damage | Conduit: +15% range, −15% cooldown | 150 |
| Sniper | Deadeye: +30% damage | Watch: +25% range, −10% cooldown | 188 |
| Rapid | Heavy: +30% damage | Overdrive: −22% cooldown | 94 |
| Mortar | Bombard: +35% damage | Battery: +15% range, −15% cooldown | 169 |

All percentages are relative to standard level-3 values, not additive with base-level percentages. Shorter cooldown means faster firing; an already-running cooldown is not reset when specializing. Damage, targeting range and firing interval use the new values in combat. Existing projectile effects, armor, splash radius, chain distance, slowing amount and duration remain unchanged. No new tower slots or types are introduced, and Campaign tower unlock requirements are unchanged.

Specializing counts as one successful upgrade and adds its price to gold spent and tower investment. The 70% sale refund includes the specialization purchase. Checkpoints add an optional `specialization` value (`null`, `"power"`, or `"utility"`) to each tower entry. Legacy saves omit the field and load unspecialized; invalid branches and specializations on towers below level 3 are rejected. Restoring a specialized tower rebuilds investment without spending gold again or duplicating counters. Back up the entire save directory before downgrading: older versions may ignore this new optional field and restore a tower without its specialization or correct refund value.

The initial specialization balance is a development proposal and requires extended Classic, Endless and Campaign playtesting. Support auras, critical hits, new status effects and additional tower archetypes are not included in Phase 7.4.

### Tower synergies (Phase 9.4)

Nearby complementary towers now provide automatic tactical damage bonuses. Build the partner within **two tiles (80 logical pixels)** of the receiving tower, measured center to center. Adjacent diagonal tiles and exactly two tiles horizontally or vertically qualify; a diagonal displacement of two tiles in both axes does not.

| Partner tower | Receiving tower | Combination | Damage bonus |
|---|---|---|---|
| Frost | Cannon | Frost bombardment | +15% against slowed enemies |
| Frost | Sniper | Shatter | +20% against slowed enemies |
| Frost | Lightning | Elemental discharge | +10% against slowed enemies |
| Lightning | Rapid | Electrical overload | +15% against all targets |
| Cannon | Mortar | Coordinated bombardment | +15% against all targets |
| Arrow | Rapid | Coordinated fire | +10% against all targets |

- Links are directional: the partner does not receive the listed bonus. Both towers retain their usual attacks.
- The strongest eligible link wins; multiple nearby partners never stack. Rapid prefers Lightning over Arrow and falls back to Arrow if Lightning is removed.
- Links are evaluated when a projectile fires. Each affected enemy is checked for an active slow at impact, including independent splash and chain targets. Global Freeze can satisfy this condition; Time Warp alone does not.
- Bonuses multiply the existing upgraded or specialized damage and round down to a whole number before armor, shields, evasion and other enemy defenses. They do not alter range, cooldown, targeting priorities, effects, rewards or prices.
- A mint-green diamond marks each linked receiving tower. Select it to see the active partner and bonus in the sidebar just above Start Wave. A conditional link remains marked even when there are no currently slowed enemies; its bonus requires a slowed target.
- Build or sell partners to change the link immediately for subsequent shots. Already-launched projectiles retain the link they had at launch.
- No new command points, hotkeys, save fields, map changes or configuration files are required. All eligible towers in Classic, Endless, Campaign (subject to unlocks) and custom maps use the same rules.
- Existing damage statistics and combat effects continue to report actual health removed, credited to the attacking tower rather than the supporting partner. Checkpoints automatically reconstruct links from saved tower types and positions.

**Try it:** Start a Classic game and place an Arrow Tower next to a Rapid Tower. Select the Rapid Tower and verify the link reads Arrow +10%. Sell the Arrow Tower and verify the marker disappears. With enough gold, add a nearby Lightning Tower and observe the stronger Rapid link. Test Frost with Cannon or Sniper on slowed enemies.

These initial percentages and the two-tile radius are provisional and will be reviewed during Phase 9.7 balance testing.

## Enemies

| Type | HP | Speed (px/s) | Reward | Ability |
|---|---:|---:|---:|---|
| Grunt | 100 | 100 | 10 | None |
| Runner | 65 | 180 | 12 | Fast movement |
| Tank | 350 | 55 | 30 | 25% armor |
| Healer | 180 | 85 | 25 | Heals nearby living allies, 15 HP/s |
| Boss | 1500 | 45 | 150 | 35% armor |
| Guard | 220 | 95 | 24 | 20% armor |
| Bulwark | 280 | 82 | 30 | 15% armor; heavy-hit resistance |
| Specter | 90 | 145 | 16 | Every third damaging hit evaded |
| Aegis | 1250 | 43 | 170 | 35% armor; threshold shields |
| Tempest | 1200 | 52 | 160 | 25% armor; phase speed boosts and slow resistance |

### Advanced enemy abilities (Phase 7.5)

Existing enemies receive additional abilities at specific wave thresholds in Classic, Endless and Campaign, including custom-map Classic and Endless runs. Abilities are based on the current wave number, not the map or difficulty. Wave composition, base enemy stats, rewards, sprite names and spawn intervals are unchanged. Ability profiles are applied after difficulty and Endless health scaling.

| Enemy | Unlock wave | Ability | Visual indicator |
|---|---:|---|---|
| Guard | 5 | Non-recharging energy shield equal to 20% of scaled maximum HP, rounded up | Blue strip above HP while shield remains |
| Tank | 6 | 50% resistance to slow strength; duration unchanged | Small cyan dot near HP |
| Healer | 7 | Regenerates 2% of scaled maximum HP per second after 2 seconds without being hit | Green dot, muted during delay |
| Boss | 10 | 25% extra movement speed at or below 40% HP | Orange ring while enraged |

An ability applies only if that enemy is actually part of a wave. Earlier occurrences of the same enemy retain the original mechanics. Grunts and Runners have no added ability.

Armor is applied first, then the shield absorbs the reduced damage, and only overflow reduces health. Shield loss is not counted as HP damage by statistics, does not block slow effects, and cannot be regenerated or restored by ally healing. Tank resistance transforms a 45% slow into a 22.5% slow; the original duration still applies. Regeneration resets its two-second delay after positive damage and cannot resurrect dead enemies or overfill HP. Healers continue their existing ally-healing ability as well. Boss enrage is threshold-based, not permanent: healing above 40% HP restores normal speed; existing slows still apply to the modified speed.

Each enemy owns independent mutable ability state. No active-wave serialization is added: the abilities and their initial state are recreated deterministically on spawning after restoring an existing wave-boundary checkpoint. Existing checkpoint and preference schemas, kills, rewards, achievements, wave definitions and tower specialization fields are preserved. Direct construction of a legacy Enemy without an ability profile retains the original behavior. New boss state is selected by enemy kind. The additional enemy difficulty is a balancing proposal; test extended sessions before release.

### Advanced enemy archetypes (Phase 9.1)

Bulwarks have 15% armor. After armor reduction, the first 35 points of damage are unchanged, and the excess is halved (rounded up). For example, a raw 100-point hit becomes 85 after armor, then 60 after resistance. Many small hits avoid the extra resistance, so Rapid and Arrow towers can be useful counters.

Specters evade every third positive incoming hit, counted independently for each living enemy, including splash and chain hits. Evasion blocks HP damage, not slowing; Frost still applies its slow on an evaded hit. Two successful hits prime the next evasion, then the counter resets. There is no random dodge chance. Multiple towers can consume the same enemy's hit cycle; use frequent attacks and slowing to keep pressure on fast Specters.

Gold brackets identify Bulwarks, and three small blue pips below Specters show the current hit cycle. The two new 32×32 PNGs can be regenerated with `python tools/generate_advanced_enemy_artwork.py`. Existing artwork and stats are unchanged.

The new enemies appear automatically in Endless from waves 11 (Bulwark) and 14 (Specter). Custom Classic waves can use either enemy from wave one; their abilities are active whenever spawned. Phase 9.1 preserves built-in Classic and Campaign wave files; Phase 9.2 changes only the final boss on stages 8 and 10. The example `examples/advanced_enemies_waves.json` can be copied to the wave import directory as `waves.json`, then imported with the custom wave editor. The example is a quick mechanic demonstration, not a balanced challenge.

No new save fields or mid-wave serialization are needed: the hit cycle is recreated at spawn. Existing v2.1.0 wave-boundary saves load normally; ongoing Endless runs encounter the updated generation rules from the next wave. Custom maps using new enemy identifiers require the Phase 9.1 source or later and are not valid in v2.1.0. Back up saves before using development versions. Damage statistics continue to measure actual HP loss, including zero for evasion. Initial enemy numbers are provisional, and the next balancing phase should reassess late Endless difficulty.

### Advanced boss encounters (Phase 9.2)

Aegis and Tempest have independent, irreversible three-phase state. A surviving hit that crosses 65% or 30% of maximum HP advances the phase. Healing cannot undo a phase, grant its benefit again, or restore spent shields. Lethal hits do not grant phase shields. The original Boss retains its reversible enrage below 40% HP from wave 10 onward.

| Boss | Phase 1 (above 65% HP) | Phase 2 (at or below 65%) | Phase 3 (at or below 30%) |
|---|---|---|---|
| Aegis | Guarded | Fortified: one-time shield worth 12% scaled maximum HP | Last Stand: another one-time 12% shield |
| Tempest | Steady: base speed | Surge: 1.25× movement | Overdrive: 1.5× movement |

Aegis begins without a phase shield. Armor applies before damage and any existing shield; a newly earned shield absorbs subsequent hits, not the hit triggering that shield. If a single surviving hit crosses both thresholds, both grants are credited (each rounded up); spending a shield or healing above a threshold cannot refresh it. Shields count separately from actual HP damage. Tempest has 25% slow-strength resistance in every phase; duration is unchanged. A 50% slow therefore reduces its speed by 37.5%. Its phase speed multiplier never reverses, even if healed.

New boss sprites have cyan, gold and red phase rings. The HUD only appears while at least one living unescaped boss is active. It displays the name, phase, number of active bosses, current/maximum HP and a health bar for the boss closest to its exit; remaining-route distance breaks selection, with stable spawn order on ties. A separate blue strip displays remaining shield capacity relative to its peak. Other bosses retain their own overhead HP and shield bars.

Classic and Campaign wave 10 on Frostline Pass uses Tempest; Ember Bastion uses Aegis. The other eight maps and all non-boss groups remain unchanged. Endless waves 5 and 10 retain standard bosses, 15 and 25 replace the last boss with Aegis, and 20 replaces the last boss with Tempest. Starting at wave 30 every fifth wave ends with Aegis and Tempest; non-boss groups, total counts and intervals are unchanged. New bosses remain selectable from the first custom Classic wave. Import `examples/boss_encounter_waves.json` as `wave_imports/waves.json` to test all three boss archetypes. The example is a mechanics demonstration, not a tuned challenge.

Original boss artwork is unchanged; regenerate the two new PNGs with `python tools/generate_boss_artwork.py`. New boss state is reconstructed on spawn, not persisted mid-wave. Existing wave-boundary checkpoints restore the current encounter definition, including updated bosses on stages 8 and 10. Custom maps with the new IDs require Phase 9.2 or later. Life loss stays at one per escaped enemy; rewards and kills use existing accounting. Record keys, map IDs and schema remain unchanged.

Normal Classic mixed-strategy automated probes completed Frostline Pass with 20/20 lives and Ember Bastion with 30/30 lives (ten waves each). These are fixed-strategy observations, not proof of player success, balance on other difficulties or packaged Windows performance. Boss health, armor, speed, rewards and phase thresholds are provisional until Phase 9.7.

## Difficulty and Targeting

| Mode | Starting gold | Lives | Enemy HP | Enemy speed | Spawn interval | Wave bonus |
|---|---:|---:|---:|---:|---:|---:|
| Easy | 350 | 25 | 75% | 90% | 110% | 30 |
| Normal | 250 | 20 | 100% | 100% | 100% | 20 |
| Hard | 225 | 15 | 125% | 110% | 90% | 15 |
| Expert | 200 | 10 | 150% | 120% | 80% | 10 |

Bonuses are awarded once per successfully completed wave, including the final wave.
Select a built tower and press T to cycle First, Last, Closest, Strongest and Weakest. First targets the eligible enemy with the shortest remaining route distance; Last targets the longest.
Strongest and Weakest refer to current health. All modes exclude dead, escaped and out-of-range enemies.

The First Stand and Crossroads use the original ten waves. Serpentine adds runners starting at wave 3; Citadel adds tanks starting at wave 3. Switchback adds Guards from wave 3 (one in wave 3, increasing to eight in wave 10). All retain the final boss. Stages 6–10 each have a new waves_level_XX.json sequence. All ten maps are available immediately in Classic and Endless. Campaign unlocks them sequentially. Records are separated by map and difficulty; older records are treated as Normal. Older checkpoints default to Normal difficulty and First targeting. Settings and checkpoint gameplay fields remain compatible with schema-1 data; Phase 7.9 writes schema-2 envelopes.

### Challenge modifiers (Phase 9.5)

Challenge modifiers are optional restrictions layered on top of Easy, Normal, Hard or Expert difficulty. They are available on all ten built-in battlefields in Classic and Endless modes. Ordinary runs retain their existing gameplay and records. Campaign and custom-map editor runs do not expose challenges in this milestone.

To configure a challenge:

1. From the main menu, choose **New Game**, then **Classic** or **Endless**.
2. Choose a built-in battlefield.
3. On the difficulty screen, select **Challenge modifiers** instead of starting a standard game.
4. Toggle any combination of the seven modifiers and cycle the base difficulty using the Difficulty button.
5. Review the personal best for the exact map, mode, difficulty and selected combination. Select **Start challenge** to begin. At least one modifier must be active.

| Modifier | Effect |
|---|---|
| Iron Defense | Starting lives reduced by 25% after base difficulty scaling, rounded down, minimum one. Emergency Repairs cannot exceed the reduced cap. |
| Resource Scarcity | Enemy bounty, wave-completion bonus and Reinforcements gold reduced by 25%, rounded down per grant. Starting gold and sale refunds are unchanged. |
| Reinforced Enemies | Base enemy health increased by 25% after difficulty scaling, rounded to a whole number; Endless scaling applies afterward. |
| Relentless Assault | Spawn intervals multiplied by 0.8 after difficulty scaling; enemy movement speed and population are unchanged. |
| Limited Arsenal | Only Arrow, Cannon and Frost towers are available. |
| No Second Chances | Emergency Repairs cannot be activated, including via its keyboard shortcut. Other support powers remain available. |
| Specialist Defense | Towers are capped at level two, so level-three specializations are unavailable. |

All seven restrictions can be combined, producing 127 non-empty combinations. The game normalizes modifier ordering and applies each restriction once. The sidebar displays C followed by the number of active modifiers; Pause and Result screens list their names. Build, upgrade and support restrictions are enforced in the action handlers, not only in button rendering.

Challenge records live in a separate `challenges` section of the existing records document, keyed by map, mode, base difficulty and canonical modifier set. Each stores best waves completed, kills, winning gold and victory status. Reopen the challenge setup with matching selections to view your personal best; it does not require starting a new run. Standard level records, Endless survival records and Campaign stars are unaffected. Completed challenge runs still contribute to general lifetime play statistics and associated achievements. Challenge-specific XP and rewards are reserved for Phase 9.6.

Wave-boundary checkpoints store the selected modifier IDs in an optional `modifiers` field. Older checkpoints without that field restore as standard runs. Restart retains the current challenge rules; starting an ordinary game clears them. Invalid IDs, duplicates, restricted tower types, excess tower levels, excess lives and incompatible mode/map combinations are rejected before live state is replaced. The save envelope stays schema 2. Back up saves before downgrading to an older build that does not understand challenge modifiers.

Initial restriction values are provisional and will be evaluated during Phase 9.7 balance testing.

## Wave Definitions (Original Maps)

| Wave | Grunt | Runner | Tank | Healer | Boss |
|---|---:|---:|---:|---:|---:|
| 1 | 5 | 0 | 0 | 0 | 0 |
| 2 | 7 | 3 | 0 | 0 | 0 |
| 3 | 8 | 5 | 0 | 0 | 0 |
| 4 | 8 | 5 | 2 | 0 | 0 |
| 5 | 10 | 6 | 3 | 1 | 0 |
| 6 | 12 | 8 | 4 | 2 | 0 |
| 7 | 12 | 10 | 5 | 2 | 0 |
| 8 | 15 | 12 | 6 | 3 | 0 |
| 9 | 18 | 15 | 8 | 4 | 0 |
| 10 | 20 | 15 | 10 | 5 | 1 |

## Architecture (Phases 7.1–7.5)

`Game` remains the application facade and owner of the current session state. Its existing callable methods are inherited from three narrowly scoped mixins rather than duplicated or rewritten. This is an incremental extraction, not a fully independent simulation engine: the mixins still use the shared `Game` state and are not intended to be instantiated on their own.

| Module | Responsibility |
|---|---|
| `game.py` | Initialization, session reset, event dispatch, checkpoint coordination, result recording and main loop |
| `systems/combat.py` | Wave start, enemy-ability assignment, combat updates, enemy resolution and wave completion |
| `core/enemy_abilities.py` | Immutable ability profiles and per-enemy defensive state |
| `systems/tower_actions.py` | Selection, unlock restrictions, construction, upgrades, specializations and selling |
| `core/specializations.py` | Immutable tower specialization profiles |
| `ui/battlefield_renderer.py` | HUD, sidebar, placement preview and frame rendering |
| `ui/sprites.py` | Cached terrain art, route shoulders, sprite rotation and contact shadows |
| `ui/environment.py` | Deterministic cosmetic scenery, cached particle sprites and real-time ambient animation |
| `ui/editor_preview.py` | Read-only partial route geometry, incremental waypoint validation and cached editor preview |
| `ui/battlefield_style.py` | Shared visual button states and clipping |
| `ui/display.py` | Window mode, viewport calculation, input mapping and frame presentation |
| `core/persistence.py` | Save, restore and record logic, including optional tower specialization |
| `ui/menu.py` | Navigation, menu rendering and display controls |

The simulation sequence remains effects → enemies → towers → projectiles → enemy resolution → wave resolution, with Phase 9.3 support timers advancing between enemy resolution and wave resolution. Results, statistics and checkpoint cleanup remain coordinated by `Game`. Phases 7.1–7.3 preserve gameplay rules. Phase 7.4 introduces optional paid tower specialization profiles and checkpoint fields. Phase 7.5 assigns late-wave enemy abilities after scaling without altering wave counts, base configurations, checkpoint schemas, or resources. Phase 7.6 extends map geometry and the custom editor to independent routes, distributes spawn queues deterministically and compares remaining route distance for targeting. Phase 7.7 adds bounded custom wave validation, modal editing, map-linked persistence and a shared loader for runtime and checkpoint validation. Phase 7.8 improves candidate selection, direct-hit processing and static rendering, adds bounded diagnostics, and audits balance without changing numeric tuning. Phase 7.9 adds schema-2 document encoding, protected lazy migration, atomic backups, explicit recovery and storage validation without changing gameplay values or map identifiers. Phase 9.4 derives tower links from the existing placement grid, snapshots the strongest eligible profile at projectile launch and evaluates conditional damage per enemy at impact. Phase 9.5 composes optional challenge modifiers with difficulty, applies gameplay restrictions in existing action handlers, validates challenge checkpoints and stores isolated personal bests. Existing tests remain regression requirements.

## Performance Optimization and Balance Review (Phase 7.8)

Enemy targeting and healing use a local broad-phase spatial grid of 80-pixel cells for sufficiently large workloads (at least 32 enemies and two consumers). Each index is built after enemy movement and only lives for the respective combat stage. Queries return an ordered superset of possible targets; existing exact range, alive/exit, priority and tie-breaking checks remain unchanged. Small workloads and very broad queries fall back to linear scanning. Single-target projectiles no longer scan unrelated enemies after applying direct damage and slow effects; multi-target impact, chain behavior and visual hits remain on the existing path.

The static battlefield is composed once per loaded GameMap and logical canvas format. The cache retains just one full logical background, with original missing-art fallbacks. HUD, effects, towers, enemies, projectiles, menus and placement previews remain dynamic. Loading a new battlefield invalidates the cache by board identity, and display resizing retains the fixed logical canvas. Existing effects already have a 400-item cap; no visual limits or simulation rules are changed.

Press **F3 while playing** to toggle diagnostics. It shows FPS, mean and p95 update/render time, active and pending enemies, towers, projectiles, effects and sample count. Up to 120 measured playing frames are retained in memory; toggling clears the window. Update time includes all simulation steps at the chosen speed; render time includes drawing and presentation. Clock throttling and event processing are excluded, so the timings are not total frame duration. The overlay displays the previous samples, is off by default and is not persisted.

### Repeatable performance and balance tools

```powershell
python tools/benchmark_combat.py --enemies 250 --towers 100 --iterations 100
python tools/benchmark_combat.py --enemies 250 --towers 100 --iterations 100 --layout clustered
python tools/balance_report.py --waves 1 10 25 50 100
```

The deterministic benchmark compares full scanning with the adaptive index, asserts matching target results and reports candidate counts and mean/p95 timings including index construction. It is a synthetic targeting workload and has no machine-dependent pass/fail timing threshold. The balance report reads actual tower configurations and calculates nominal single-target DPS, DPS per 100 invested gold, range and cooldown for base, upgraded and specialized builds. It also summarizes Normal Endless health, initial shield HP, spawn interval and enemy counts. These metrics omit important gameplay factors such as armor, range coverage, healing, splash, chain and slow effects. Phase 8.6 adds fixed-step gameplay probes and an alternating whole-render-path benchmark; see the dedicated [Phase 8.6 report](docs/PHASE_8_6_BALANCE_REPORT.md) for the targeted tuning and measured limitations.

Import `examples/Four_Lane_Stress_Test.json` through the existing map import inbox to test four independent routes and three 250-enemy custom Classic waves with rapid spawning. Test original maps, later Endless waves, tower specializations, custom maps, 1x/3x speed and real fullscreen performance. See [Performance baseline and playtest matrix](docs/PERFORMANCE_BASELINE.md) for the measured synthetic baseline and comparison methodology. Local Pygame gameplay and packaged testing remain necessary; no real-world FPS gain is promised.

## Save Migrations and Compatibility (Phase 7.9)

The four player documents (checkpoint, preferences, records and statistics) support legacy flat schema-1 JSON and new schema-2 envelopes. A new envelope stores the schema number, document kind, original gameplay payload and a SHA-256 checksum of canonical JSON. The public Store API still returns flat dictionaries. Reads do not modify legacy data. The first successful write or an explicit migration creates a byte-for-byte legacy original before replacing the live file with schema 2. Unknown legacy payload fields are preserved by migration; existing game-specific defaults and validators still govern actual gameplay restoration. No historical counters are invented.

Malformed documents, duplicate JSON keys, nonfinite numbers, invalid schemas, incorrect kinds and checksum mismatches are rejected. Documents above 64 MiB require manual handling. Unsupported and unreadable live files are protected from normal writes and clears, preventing default state from silently overwriting them. Checksums detect accidental corruption, not authenticity. Legacy files have no embedded integrity hash, and storage validation does not guarantee semantic checkpoint validity.

Backups in the save directory include exact content-derived schema-1 originals, one rolling previous valid file per document, and content-derived archives of live data displaced during explicit recovery. Backup creation must succeed before live replacement. File replacement is atomic per document; multi-file migrations are not transactions. Exit all game instances before managing saves.

```powershell
python tools/manage_saves.py status
python tools/manage_saves.py migrate
python tools/manage_saves.py backups checkpoint
python tools/manage_saves.py recover checkpoint checkpoint-previous.json --confirm
```

Use `--directory PATH` before a subcommand to work with an isolated directory. An explicit migration preflights selected documents before writing. Recovery validates the named backup, archives replaced live data, and restores the exact bytes only after confirmation. There is no automatic fallback to stale checkpoints. The rolling checkpoint backup may refer to a previously completed or replaced run. Recover only intentionally and prefer full directory backups for consistent multi-file restoration.

The included `examples/legacy_saves` directory contains four synthetic schema-1 documents and one legacy custom map for verification. Custom map and wave JSON formats and content identifiers are unchanged. The status tool checks custom map identities without rewriting their data. See [Save migrations and recovery](docs/SAVE_MIGRATIONS.md) for fixture testing, backup procedures and recovery instructions.

**Downgrade warning:** releases that only understand schema 1 cannot read schema-2 live data. Back up the entire save directory before upgrading and use an untouched pre-upgrade copy in a separate directory when running older releases. Do not reuse schema-2 live saves with old executables.

## Project Structure

```text
Simple_TowerDefense/
├── .github/
│   ├── workflows/release.yml
│   ├── workflows/ci.yml
│   └── dependabot.yml
├── assets/
│   ├── images/  # Terrain, tower and enemy PNGs
│   └── sounds/  # Original WAV music and effects
├── data/
│   ├── maps/
│   │   ├── level_01.json
│   │   ├── level_02.json
│   │   ├── level_03.json
│   │   ├── level_04.json
│   │   ├── level_05.json
│   │   ├── level_06.json
│   │   ├── level_07.json
│   │   ├── level_08.json
│   │   ├── level_09.json
│   │   └── level_10.json
│   ├── enemies.json
│   ├── towers.json
│   ├── waves.json
│   ├── waves_level_03.json
│   ├── waves_level_04.json
│   ├── waves_level_05.json
│   ├── waves_level_06.json
│   ├── waves_level_07.json
│   ├── waves_level_08.json
│   ├── waves_level_09.json
│   └── waves_level_10.json
├── src/simple_tower_defense/
│   ├── core/
│   │   ├── save_migrations.py
│   │   ├── save_store.py
│   │   ├── themes.py
│   │   ├── custom_waves.py
│   │   ├── difficulty.py
│   │   ├── persistence.py
│   │   ├── endless.py
│   │   ├── campaign.py
│   │   ├── custom_maps.py
│   │   ├── statistics.py
│   │   ├── challenges.py
│   │   ├── synergies.py
│   │   ├── bosses.py
│   │   ├── support.py
│   │   ├── specializations.py
│   │   ├── enemy_abilities.py
│   │   ├── game_map.py
│   │   ├── tower_config.py
│   │   └── wave_config.py
│   ├── entities/
│   │   ├── enemy.py
│   │   ├── projectile.py
│   │   └── tower.py
│   ├── systems/
│   │   ├── combat.py
│   │   ├── support_actions.py
│   │   ├── tower_actions.py
│   │   ├── placement.py
│   │   └── spawner.py
│   ├── ui/
│   │   ├── wave_editor.py
│   │   ├── display.py
│   │   ├── battlefield_style.py
│   │   ├── battlefield_renderer.py
│   │   ├── menu.py
│   │   ├── editor.py
│   │   ├── statistics_screen.py
│   │   ├── editor_preview.py
│   │   ├── environment.py
│   │   ├── sprites.py
│   │   ├── effects.py
│   │   └── audio.py
│   ├── game.py
│   ├── resources.py
│   └── settings.py
├── tests/
│   ├── test_ui.py
│   ├── test_sprites.py
│   ├── test_effects.py
│   ├── test_audio.py
│   ├── conftest.py
│   ├── test_persistence.py
│   ├── test_difficulty.py
│   ├── test_resources.py
│   ├── test_content_expansion.py
│   ├── test_statistics.py
│   ├── test_statistics_integration.py
│   ├── test_game_architecture.py
│   ├── test_battlefield_visuals.py
│   ├── test_display.py
│   ├── test_challenges.py
│   ├── test_synergies.py
│   ├── test_support_powers.py
│   ├── test_boss_encounters.py
│   ├── test_specializations.py
│   ├── test_enemy_abilities.py
│   ├── test_enemy_abilities_integration.py
│   ├── test_multi_routes.py
│   ├── test_multi_routes_integration.py
│   ├── test_custom_waves.py
│   ├── test_custom_waves_integration.py
│   ├── test_performance.py
│   ├── test_performance_integration.py
│   ├── test_save_migrations.py
│   ├── test_save_migration_integration.py
│   ├── test_release_verification.py
│   ├── test_themes.py
│   ├── test_theme_artwork.py
│   └── test_battlefield_expansion.py (plus existing test modules)
├── tools/
│   ├── generate_theme_artwork.py
│   ├── verify_release.py
│   ├── manage_saves.py
│   ├── benchmark_combat.py
│   ├── balance_report.py
│   ├── benchmark_render.py
│   ├── playtest_balance.py
│   ├── build_release.py
│   ├── release_launcher.py
│   └── version_info.txt
├── .gitignore
├── main.py
├── pyproject.toml
├── requirements.txt
├── requirements-build.txt
├── RELEASE_NOTES.md
├── THIRD_PARTY_NOTICES.md
└── README.md
```

## Configuration

- `data/maps/level_01.json` through `level_10.json`: battlefields and starting resources.
- `data/towers.json`: tower statistics and special effects.
- `data/enemies.json`: enemy archetypes.
- `data/waves.json` and `data/waves_level_*.json`: wave composition and spawn intervals.
- `core/difficulty.py`: difficulty multipliers and wave bonuses.

## Artwork

Original programmatically drawn PNG artwork is stored in `assets/images/`. Terrain uses four grass and four path variants; spawn and exit tiles use distinct markers. Towers have rotating barrels, enemies face their next waypoint, and health bars and upgrade indicators remain visible. No external artwork downloads or additional runtime dependencies are required. Missing artwork falls back to basic graphics.

## Combat Effects

Effects are driven by simulation time, pause with gameplay, and reset when starting a level. The effects manager retains at most 400 transient visuals. Damage labels reflect actual health lost after armor and overkill; lightning arcs follow the actual chain hits. Enemy motion uses a distance-based bob, and turret recoil is visual only. No new dependencies are required.

## Audio and Music

Original synthesized WAV assets are stored in `assets/sounds/`. Menu and battle music loop; victory and defeat play one-shot jingles. Towers have individual firing sounds, and Cannon impacts, enemy defeats, purchases, upgrades, sales and wave starts have sound effects.

Open Settings from the main or pause menu to change master (80% default), music (40%) and effects (70%) volume. Each click advances the selected setting by ten percentage points, wrapping from 100% to 0%. Mute preserves the selected volumes. Effective volume is master multiplied by category volume. Settings are saved locally. Music pauses in pause/settings/restart-confirmation screens; effects stop on those transitions. Audio is optional and missing audio devices or assets do not prevent gameplay. Audio playback is real-time rather than accelerated by simulation speed.

## Testing and Code Quality

```powershell
python -m pip check
python -m ruff check .
python -m ruff format . --check
python -m pytest -v
python -m pytest --cov --cov-report=term-missing --cov-report=html
```

Open HTML coverage on Windows with `Start-Process .\htmlcov\index.html`.

The test suite covers map geometry, enemy movement, spawning, tower configuration, targeting, placement, projectile impacts, combat economy and expanded gameplay effects. Eight additional tests cover pause, resume, speed cycling, restart, map selection, settings navigation, victory and defeat. Three additional sprite tests cover asset loading, missing assets and cache reuse. Five additional effects tests cover expiration, capacity, actual damage recording, combat independence and cancelled projectiles. Five additional audio tests cover missing devices, volume multiplication, mute, cycling and invalid categories. Nine additional persistence tests cover storage, invalid files, restoration, active-wave restrictions, settings and records. Ten additional difficulty, targeting, map, record and menu test cases are included. Two additional resource path tests cover source and frozen locations. Six additional content expansion tests cover configurations, armor, waves, splash damage, checkpoints and sidebar shortcuts. Ten additional survival tests cover wave generation, scaling, records, progression, persistence and navigation. Eleven additional campaign tests cover stars, XP, unlocks, records, menu navigation and checkpoint validation. Four lightning-arc regression cases were added during v1.2.0 validation. Sixteen additional custom-map cases cover route validation, immutable storage, import integrity and gameplay integration. Fifteen additional statistics cases cover aggregation, duplicate prevention, historical achievements, invalid counters, failed writes, checkpoint restoration, actual damage, economy, wave completion and dashboard navigation. Four architecture regression cases check the public method API, simulation order, pause behavior and wave labels. Six Phase 7.2 regression cases cover replacement asset loading, route border continuity and caching, missing terrain art fallback, missing tower art fallback, enemy rendering at the end of a route, and button states and clipping. Ten Phase 7.3 regression cases cover viewport geometry, letterboxing, preference validation, scaled menu and editor input, screen presentation, Settings layout and display preference round-trip. Seventeen Phase 7.4 regression cases cover all fourteen branches, prerequisites, invalid purchases, economy, statistics, sidebar buttons, keyboard input, specialized and legacy checkpoints, and malformed checkpoint rejection. Nineteen Phase 7.5 regression cases cover ability unlock boundaries, baseline configuration immutability, independent shield state, slow resistance, regeneration, enrage, projectile damage accounting, movement, wave assignment and checkpoint compatibility. Nineteen Phase 7.6 cases cover legacy identifiers, multi-route storage, validation, geometry, spawning, targeting, editor controls and checkpoints. Twenty-eight Phase 7.7 cases cover ordered groups, validation limits, map identity, standalone import/export, mode selection, editor operations, custom victory and checkpoint restoration. Twenty-six Phase 7.8 cases cover ordered spatial queries, adaptive thresholds, bounded metrics, targeting parity, healing parity, direct and multi-target impacts, terrain cache invalidation and diagnostics. Twenty-seven Phase 7.9 cases cover schema migration, exact backups, checksums, corrupted/future documents, write failures, explicit recovery, preferences, statistics and custom-map checkpoint compatibility. Five Phase 7.10 release-verification cases cover metadata alignment, archive structure, checksum mismatch, missing release notes and invalid manifest filenames. Phase 8.1 adds 24 regression cases covering default map compatibility, accepted and invalid theme IDs, legacy custom-map hashes, themed revisions, fallback palettes, texture lookup, cache invalidation, editor import and themed/legacy checkpoint restoration. Phase 8.2 adds 14 regression cases covering native opacity and dimensions, variant uniqueness, deterministic generator pixel parity, real terrain rendering, theme cache invalidation and protection of legacy files when generating new art. Phase 8.3 adds 24 regression cases covering geometry, wave selection, all new map checkpoint/spawn paths, legacy campaign rewards and achievements, new records, level button layout and records paging. The existing full-Campaign test now expects ten stages. Phase 8.4 adds 24 regression cases covering all five artwork sets, generator parity, deterministic layout on all ten maps, isolated RNG, custom map identity, particle bounds, clipping, missing artwork, construction and sale, checkpoint parity, terrain cache reuse and frame-speed-independent pause behavior. Phase 8.5 adds 24 regression cases covering preview pixel parity across five themes, incomplete drafts, theme and grid controls, cache reuse, early waypoint validation, route controls, layout fit, immutable themed revisions, preserved waves and modal shortcut isolation. Phase 8.6 adds 32 regression cases covering tuned tower stats and original prices, specialized checkpoint investment, exact cardinal rotation and range overlay pixel parity, cache capacity, five targeting modes, probe isolation/determinism and all ten map/wave bounds. Phase 8.7 adds 15 regression cases for missing expansion resources, missing shipped docs/examples, unsafe or duplicate ZIP paths, empty required files and stale release metadata. Phase 9.1 adds 24 regression cases covering heavy-hit resistance, evasion, direct and secondary projectile damage, slow compatibility, bounded Endless replacements, sprite resources, custom waves, and checkpoints. Phase 9.2 adds 28 regression cases for boss thresholds, shields, evasion of repeat phase triggers by healing, movement, spawn cadence, HUD selection, sprites, checkpoints and rewards. Phase 9.3 adds 36 regression cases for command point transactions, cooldowns, targeting, shield/evasion compatibility, lives, gold, temporary effects, pause, checkpoints and input. Phase 9.4 adds 28 regression cases for all six combinations, link geometry, non-stacking priority, per-target slow checks, enemy defenses, placement and sale, in-flight snapshots, stats, upgrades, checkpoint reconstruction, rendering and Global Freeze. Phase 9.5 adds 38 regression cases covering modifier validation, canonical combinations, mode restrictions, difficulty composition, income and support transactions, tower restrictions, checkpoint validation, legacy saves, separate records and menu interaction. Expected total: 626 if previous tests are unchanged; use Pytest output as authoritative.

## Continuous Integration

GitHub Actions validates Python 3.12 on Windows and Ubuntu on pushes, pull requests to main and manual dispatch. It checks dependencies, linting, formatting, tests, coverage and package imports. SDL dummy drivers support headless testing. Dependabot proposes dependency and workflow updates for review.

## Building a Windows Release

Use Windows x64 with Python 3.12 x64 and an activated development environment.

```powershell
python -m pip install -e ".[dev]" -r requirements-build.txt
python -m pip check
python -m ruff check .
python -m ruff format . --check
python -m pytest -v
python tools/verify_release.py
python tools/build_release.py
python tools/verify_release.py --artifacts
```

PyInstaller 6.22.3 creates a one-directory application with a windowed launcher, icon and Windows version metadata. The build bundles assets and data, docs and example maps/waves, launches the frozen application from a temporary working directory with isolated save storage, loads, renders and checks checkpoints on all ten built-in maps, decodes PNG/WAV resources and checks checkpoint save/restore, including Endless, Campaign and custom maps, and verifies statistics checkpoint persistence and dashboard rendering. The v2.0.0 smoke test also exercises a two-route custom Classic map with custom waves, exact schema-1 checkpoint preservation and migration, schema-2 restoration, and alternating route spawns. Phase 8.2 additionally requires every themed PNG and checks rendering and checkpoint restoration for all four new environments. Phase 8.4 additionally requires all fifteen decoration PNGs and checks scenery layout parity across themed checkpoint restoration. Phase 8.5 exercises both editor views and checks scenery parity with gameplay across all five environments. A successful smoke test produces the release ZIP and SHA-256 checksum in `release/`. Intermediate files are under `build/release/`; these directories are ignored by Git. The smoke test does not replace interactive gameplay, real audio hardware or clean-machine testing.

The `Windows Release` GitHub Actions workflow supports manual builds and runs on tag `v2.1.0`. It validates source, builds and smoke-tests on Windows x64, and uploads only the explicitly named v2.1.0 ZIP and SHA-256 manifest as an artifact. Manual branch builds do not create a draft release. A successful tag build creates a draft GitHub release. Review the draft and test the archive on a Windows computer without Python before publishing. Confirm project licensing and third-party distribution obligations first. Do not commit generated executables or credentials.

Phase 8.7 published v2.1.0. The instructions in this section describe that release tooling; during Phase 9, use source validation and do not publish new builds with the old version metadata. Do not overwrite previous public releases. For the eventual v2.2.0 release, first update the version guards, workflow and release documents, then tag the validated main commit once. Release verification checks the package, application, Windows version information, release workflow, README and release notes. Artifact verification checks the exact SHA-256 manifest filename, ZIP integrity, member paths and the full source resource/documentation inventory; it does not authenticate the publisher or replace executable testing. Update [the release checklist](docs/RELEASE_CHECKLIST.md) for the new version and complete it before tagging or publishing. Do not recreate the v1.5.0 or v2.0.0 tags.

The build uses PyInstaller's frozen resource directory for read-only assets and the existing user data directory for saves. Phase 7.9 recognizes legacy schema-1 and current schema-2 player documents. See `RELEASE_NOTES.md` and `THIRD_PARTY_NOTICES.md`.

## Development Workflow

For the v2.2.0 development cycle, use `development/v2.2.0` as an integration branch based on the published v2.1.0 main commit. Create short-lived feature branches from it; validate locally, commit and push, open a pull request targeting the integration branch, verify push CI and merge. The existing pull-request workflow targets main, so integration-branch PRs rely on push CI unless workflow filters are explicitly expanded later. Keep main stable until the integration PR is ready; preserve the v2.1.0 release. At Phase 9.8, align v2.2.0 release metadata, validate the complete product, merge the integration branch into main, verify CI and create the new v2.2.0 tag once; never overwrite existing tags.

## Development Roadmap

- Phase 1: Project foundation and game loop.
- Phase 2: Map configuration, enemy movement and spawning.
- Phase 2.5: Continuous integration and dependency monitoring.
- Phase 3: Tower placement, targeting, projectile combat and economy.
- Phase 4: Multiple towers and enemies, special effects, upgrades, selling and finite waves.
- Phase 5: Main menu, pause/resume, speed controls, restart, settings and level selection.
- Phase 6.1: Terrain textures and tower/enemy sprites.
- Phase 6.2: Animation and combat effects.
- Phase 6.3: Original audio and volume controls.
- Phase 6.4: Checkpoints, persistent preferences and level records.
- Phase 6.5: Difficulty profiles, additional levels, targeting and records screen.
- Phase 6.6: Windows packaging, build automation and release preparation.
- v1.1.0: Rapid and Mortar towers, Guard enemies and Switchback.
- v1.2.0: Endless survival mode.
- v1.3.0: Campaign progression and unlockables.
- v1.4.0: Custom map editor.
- v1.5.0: Achievements and detailed statistics.
- Phase 7.1 (v2.0.0): Architecture refactoring and technical debt.
- Phase 7.2 (v2.0.0): Graphical overhaul.
- Phase 7.3 (v2.0.0): Responsive UI and resolution settings.
- Phase 7.4 (v2.0.0): Advanced tower specializations.
- Phase 7.5 (v2.0.0): Advanced enemy abilities.
- Phase 7.6 (v2.0.0): Multiple enemy paths.
- Phase 7.7 (v2.0.0): Custom wave editor.
- Phase 7.8 (v2.0.0): Performance optimization and balance review.
- Phase 7.9 (v2.0.0): Save migrations and compatibility.
- Phase 7.10 (v2.0.0): Final testing, release metadata and distribution verification.
- Phase 8.1 (v2.1.0 development): Environmental theme architecture.
- Phase 8.2 (v2.1.0 development): Environmental artwork.
- Phase 8.3 (v2.1.0 development): Battlefield expansion.
- Phase 8.4 (v2.1.0 development): Environmental decorations.
- Phase 8.5 (v2.1.0 development): Custom map editor enhancements.
- Phase 8.6 (v2.1.0 development): Balance, performance and compatibility.
- Phase 8.7 (v2.1.0): Final testing, release metadata and distribution verification.
- Phase 9.1 (v2.2.0 development): Advanced enemy archetypes and defensive mechanics.
- Phase 9.2 (v2.2.0 development): Boss encounters and unique abilities.
- Phase 9.3 (v2.2.0 development): Player abilities and battlefield support powers.
- Phase 9.4 (v2.2.0 development): Tower synergies and combination effects.
- Phase 9.5 (v2.2.0 development): Difficulty modifiers and challenge modes.
- Phase 9.6 (planned): Progression and rewards.
- Phase 9.7 (planned): Balance and performance.
- Phase 9.8 (planned): v2.2.0 release preparation.

## Known Limitations

- Challenges are currently available on built-in Classic and Endless maps only. Personal bests are viewed through the challenge setup screen; separate challenge XP, unlocks and rewards are planned for Phase 9.6.

- All five themes have terrain artwork; missing PNGs fall back to their palettes. Theme selection is supported through map JSON and the interactive editor; the editor previews the full textures and static scenery.

- Late-wave enemy ability values require balance playtesting; splitting enemies and elemental resistances are not included; Phases 9.1–9.2 add four new archetypes with provisional balance.

- Specialization and synergy bonuses require balance playtesting. Tower links are directional and limited to one bonus per receiver; no respec, arbitrary aura stacking or new status effects are included.

- Display scaling retains the logical 1280×720 viewport. Small windows shrink text; no independent widget reflow or multi-monitor placement controls.

- Lifetime statistics cover completed runs from v1.5.0 onward, not abandoned runs or historical totals; record-derived achievements can recognize earlier play. All saves and achievements are local.

- Custom maps use a fixed grid and up to four tile-disjoint routes; route junctions, shared endpoints and per-route wave assignment are not supported. Custom waves are limited to Classic custom maps; no custom terrain types or built-in file picker yet.

- Campaign rewards and limited initial tower access require manual balance testing. XP is derived from best stage ratings rather than repeatable experience gains.

- Endless wave generation is deterministic and uses the same composition rules across maps; map-specific wave files apply to Classic and Campaign; embedded waves apply to custom Classic maps only.

- The original two maps share a wave configuration; the new maps have their own.
- Saves are single-slot wave-boundary checkpoints, not mid-wave snapshots.
- Starting a new level or restarting replaces the previous checkpoint.
- Menus use mouse navigation with Escape for back/resume.
- Automated balance probes cover all ten maps, Normal Campaign and twenty Endless waves on Ember Bastion; extended human playtesting and Windows performance validation remain necessary.
- Walking motion uses sprite bobbing rather than individual frame artwork.
- Source and packaged layouts are supported; public binaries target Windows x64 only.
- The executable is unsigned; no installer or automatic updater is included.
- Difficulty values require playtesting; no automatic balance guarantee.

## Changelog

### v2.2.0 development — Phase 9.5

- Add seven optional difficulty modifiers, combined independently with four base difficulties in Classic and Endless modes.
- Add a challenge setup screen, active modifier indicators, pause/result details and combination-specific personal bests.
- Enforce resource, enemy health, spawn, arsenal, upgrade and support restrictions in the gameplay pipeline.
- Add optional checkpoint modifier IDs with canonical validation and backward-compatible standard runs.
- Preserve standard records, Campaign stars, tower synergies and schema-2 storage.
- Add 38 automated regression cases (626 total) and expand the application smoke test.
- Keep release metadata at 2.1.0 until release preparation.

### v2.2.0 development — Phase 9.4

- Add six proximity-based damage synergies with a fixed two-tile range and deterministic strongest-link priority.
- Apply conditional bonuses per actual slowed target, including splash and chain attacks; preserve existing enemy defenses.
- Add battlefield receiver markers and a selected-tower link label.
- Preserve base tower prices, upgraded/specialized stats, checkpoint schemas, and actual-damage statistics.
- Add 28 automated regression cases (588 total) and extend smoke testing to linked towers and checkpoint restoration.
- Keep release metadata at 2.1.0 during v2.2.0 development.

### v2.2.0 development — Phase 9.3

- Add Meteor Strike, Global Freeze, Emergency Repairs, Overcharge, Reinforcements and Time Warp.
- Introduce a bounded Command Point pool and simulation-time cooldowns, with no passive recharge.
- Add a support sidebar, hotkeys, targeting preview, clear unavailable-power labels and timed-effect rings.
- Integrate support damage/earned gold with existing statistics and add optional, validated wave-boundary checkpoint state.
- Add 36 automated regression cases (560 total) and expand source/frozen smoke testing.
- Preserve v2.1.0 release metadata and all existing maps, towers and wave files.

### v2.2.0 development — Phase 9.2

- Add Aegis and Tempest with one-time shield thresholds, persistent speed phases and original sprites.
- Integrate new bosses into stages 8 and 10, late Endless boss cycles and custom waves.
- Display active boss health, phase and shield in the HUD, without changing targeting or economy.
- Extend packaged smoke checks and add 28 automated regression cases (524 total).
- Preserve previous release metadata and wave-boundary save schemas; no v2.2.0 release is created yet.

### v2.2.0 development — Phase 9.1

- Add Bulwark and Specter archetypes with deterministic heavy-hit resistance and evasion.
- Add two original sprites, a reproducible artwork generator, and a custom wave example.
- Introduce bounded replacements in Endless waves 11 and 14 onward while preserving the first ten waves and all finite built-in encounters.
- Extend the custom wave editor and release smoke test; add 24 regression cases.
- Preserve save schema, previous release metadata, existing towers and the published v2.1.0 tag.

### 2.1.0 — Phase 8.7

- Align package, application, Windows executable and release workflow metadata at 2.1.0.
- Require every source resource and shipped documentation/example file in the release ZIP; reject empty required members and unsafe or duplicate archive paths.
- Include documentation and example maps/waves with the distribution.
- Publish only the explicitly named v2.1.0 ZIP and SHA-256 manifest to the draft release.
- Update release notes and the owner release checklist; add 15 regression cases (472 total).

### 2.1.0 — Phase 8.6

- Improve Cannon, Lightning, Sniper and Rapid tower base combat values while preserving economy and existing save compatibility.
- Add deterministic gameplay balance probes and a paired cached/uncached crowded-battlefield render benchmark.
- Cache exact cardinal enemy sprite rotations and translucent tower range overlays, and reuse squared range during target filtering.
- Document automated balance outcomes, remaining Expert challenge and measured performance limitations.
- Add 32 regression cases; preserve all map and wave files, record keys, save schema and v2.0.0 release metadata.

### 2.1.0 — Phase 8.5

- Add interactive theme cycling, artwork/grid view switching and mouse-accessible route selection, addition and removal.
- Render all five themes with actual terrain textures and deterministic scenery in a cached editor preview, even for incomplete drafts.
- Reject invalid, crossing and retraced waypoints immediately and show route readiness and valid/invalid hover indicators.
- Preserve saved-map identities, custom waves, multiple routes, resources and checkpoint compatibility.
- Expand release smoke testing to both editor views and preview/gameplay scenery parity.
- Add 24 regression cases; retain the existing map and save formats and v2.0.0 release metadata.

### 2.1.0 — Phase 8.4

- Add fifteen original transparent scenery sprites for all five themes and their reproducible Pygame generator.
- Place bounded theme-specific scenery deterministically on buildable tiles; hide it under occupied tiles.
- Add bounded, theme-specific ambient particles, independent of combat speed and frozen during menus.
- Preserve existing map geometry, gameplay, terrain and unit artwork, save schema and release metadata.
- Require decoration artwork in release smoke tests and verify scenery layout across checkpoint restoration.
- Add 24 automated regression cases.

### 2.1.0 — Phase 8.3

- Add five themed built-in maps, five ten-wave configurations and dual/triple-route challenges.
- Expand the level selector to ten maps and page the Records screen in sets of five, with arrow-key navigation.
- Extend Campaign to ten sequential stages, preserve earlier unlocks and best stars, and retain original achievement requirements.
- Exercise rendering and checkpoint restoration for all ten maps in release smoke testing.
- Add 24 regression cases and update the existing full-Campaign test.
- Retain original map/wave files, player schema 2 and v2.0.0 release metadata.

### 2.1.0 — Phase 8.2

- Add 32 original 40×40 terrain texture PNGs for Woodlands, Desert, Frozen Highlands and Volcanic Wasteland.
- Add a deterministic standard-library-only asset generator and verify native texture dimensions, opacity, variant diversity and pixel parity.
- Verify actual themed terrain drawing and cache invalidation with the new textures.
- Extend release-launcher smoke testing to require theme PNGs, render each new environment and restore its checkpoint.
- Preserve all original Grasslands and unit sprites, gameplay values, map identities, save schema and v2.0.0 release metadata.

### 2.1.0 — Phase 8.1

- Add immutable registry for five cosmetic environmental themes with safe asset naming.
- Preserve default/legacy map hashes and store non-default theme IDs in custom-map revisions.
- Integrate themed fallback colors, textures, road shoulders and terrain cache invalidation.
- Preserve themes when importing, editing, saving and restoring custom maps.
- Add five example maps and theme regression coverage.
- Preserve v2.0.0 package and distribution metadata until final v2.1.0 release preparation.

### 2.0.0 — Phase 7.10

- Align package, application, Windows executable and release workflow version metadata.
- Extend frozen smoke testing to custom routes, waves and save migration.
- Add archive and SHA-256 verification, full release notes and release checklist.
- Includes Phases 7.1–7.9 below.

#### Phase 7.9

- Added checksummed schema-2 player documents with schema-1 read compatibility.
- Added lazy migration, exact legacy originals, rolling previous saves and explicit recovery.
- Protected corrupted or unsupported documents from ordinary replacement and clearing.
- Added save inspection/migration/recovery CLI and synthetic legacy fixtures.
- Preserved custom map identifiers, gameplay fields and existing mode behavior.
- Added twenty-seven regression cases; complete local and packaged validation remains required.

#### Phase 7.8

- Added adaptive ordered enemy spatial queries for tower targeting and healing.
- Skipped unnecessary enemy scans for single-target projectile impacts.
- Cached one static battlefield background without caching dynamic entities.
- Added optional F3 diagnostics with bounded update/render timing samples.
- Added a synthetic targeting benchmark, read-only balance audit and four-lane stress scenario.
- Preserved gameplay rules, configuration values and save schemas.
- Added twenty-six regression cases; full local and packaged validation remain required.

#### Phase 7.7

- Added a custom Classic wave editor with configurable intervals and ordered enemy groups.
- Added optional embedded waves to custom map JSON and content identifiers.
- Added standalone wave import/export and a three-wave, two-route example battlefield.
- Unified runtime and checkpoint wave selection; retained default Classic, Endless and Campaign behavior.
- Added twenty-eight regression cases; full local gameplay and frozen build validation remain required.

#### Phase 7.6

- Added optional additional routes and a two-route example map.
- Extended map validation, editor controls, route rendering and placement geometry.
- Distributed enemy spawns across routes in deterministic rotation.
- Updated First and Last targeting to compare remaining route distance.
- Preserved legacy single-route identifiers, checkpoint schema and built-in maps.
- Added nineteen regression cases; manual gameplay and frozen build validation remain required.

#### Phase 7.5

- Added Guard shields, Tank slow resistance, Healer self-regeneration and Boss enrage at deterministic wave thresholds.
- Added independent ability state and health indicators.
- Applied abilities after difficulty and Endless scaling without changing wave composition.
- Preserved actual HP damage accounting, rewards and wave-boundary checkpoint compatibility.
- Added nineteen regression cases.
- Retained version 1.5.0 during v2.0.0 development.

#### Phase 7.4

- Added two mutually exclusive specialization branches for each of the seven towers.
- Added one-time specialization purchase, hover stat preview, keyboard controls and sidebar buttons.
- Applied specialized damage, range and cooldown to combat without changing existing special effects.
- Added optional checkpoint fields, investment reconstruction and existing upgrade/spending statistics integration.
- Added seventeen regression cases.
- Retained package version 1.5.0 during v2.0.0 development.

#### Phase 7.3

- Added a separate logical-canvas display controller.
- Added resizable windowed mode, desktop fullscreen, F10/F11 shortcuts and desktop-fitting resolution presets.
- Added aspect-preserving frame scaling and inverse mouse-coordinate mapping for all screens.
- Added compact Settings layout and persistent optional display preferences.
- Added ten display regression tests.
- Kept version metadata at 1.5.0 during v2.0.0 development.

#### Phase 7.2

- Replaced all 30 gameplay PNGs with original refreshed terrain and unit artwork.
- Added cached road edge overlays and translucent entity shadows.
- Preserved missing-art fallbacks, turret recoil, enemy motion and combat effects.
- Added shared button styling without changing input rectangles or menu behavior.
- Added six presentation regression tests.
- Retained package version 1.5.0 during v2.0.0 development.

#### Phase 7.1

- Extracted 19 existing Game methods into combat, tower-action and battlefield-renderer mixins.
- Preserved Game method signatures and bodies, shared session state, simulation order and existing persistence.
- Added four architecture regression tests.
- Kept version metadata at 1.5.0 during v2.0.0 development.

### 1.5.0

- Added seventeen persistent achievements and milestone notifications.
- Added lifetime and per-tower counters, idempotent completed-run aggregation, checkpointed statistics and paged dashboard with custom records.
- Recognized historical Campaign, Endless and custom-map library milestones without fabricating lifetime totals.
- Added fifteen regression cases and expanded packaged smoke testing.

### 1.4.0

- Added graphical waypoint editor, custom map library, JSON import/export and Classic/Endless playtesting.
- Added content-addressed storage and validation of custom checkpoints.
- Added sixteen test cases and extended packaged smoke testing.

### 1.3.0

- Added separate Campaign mode, sequential stage and tower unlocks, stars, XP and player levels.
- Added campaign-aware records, menu summaries and checkpoint validation.
- Added eleven campaign regression cases and extended packaged smoke testing.
- Preserved the v1.2.0 lightning rendering correction.


### 1.2.0

- Added Classic and Endless mode selection.
- Added deterministic survival waves, recurring bosses and scaling health.
- Added mode-aware checkpoints, records and restart.
- Added ten automated tests and expanded packaged smoke testing.

### 1.1.0

- Added Rapid and Mortar towers, Guard enemies, and Switchback with ten unique waves.
- Added five PNG sprites and two firing sounds.
- Expanded sidebar and keyboard selection to seven towers.
- Retained schema 1 checkpoint compatibility; expanded packaged smoke test to five maps.
- Added six regression tests and updated release metadata.

### 1.0.0

- Added Windows x64 standalone packaging, icon and version metadata.
- Added resource path resolution for frozen applications.
- Added packaged smoke tests, ZIP creation and SHA-256 checksums.
- Added manual and tag-triggered release automation with draft publication.
- Added two automated resource path tests.

### 0.9.0

- Added four difficulty profiles, two maps, map-specific waves and wave bonuses.
- Added five targeting priorities, a records screen and difficulty-aware checkpoints.
- Added ten automated test cases.

### 0.8.0

- Added wave-boundary checkpoints, persistent preferences and level records.
- Added atomic JSON storage and nine persistence tests.

### 0.7.0

- Added original synthesized menu and battle music, result jingles and combat sounds.
- Added master, music, effects and mute settings.
- Added optional mixer support and five audio tests.

### 0.6.0

- Added movement-based enemy bobbing and turret recoil.
- Added projectile trails, impact bursts, cannon splash rings, lightning arcs and frost rings.
- Added floating actual damage and gold rewards.
- Added a bounded simulation-time effects manager and five tests.
- Kept combat statistics and wave rules unchanged.

### 0.5.0

- Added 25 original PNG assets for terrain, tower bases, barrels and enemies.
- Added cached sprite loading, textured maps, rotating turrets and directional enemies.
- Preserved combat rules and added geometric fallback rendering.
- Added three sprite tests.

### 0.4.0

- Added main menu, level selection, pause/resume, restart confirmation and result screens.
- Added Crossroads, a second map.
- Added 1x, 2x and 3x simulation speed and FPS display toggle.
- Added eight UI and state integration tests.

### 0.3.0

- Added Cannon, Frost, Lightning and Sniper towers.
- Added Runner, Tank, Healer and Boss enemies.
- Added armor, slowing, healing, splash and chain attacks.
- Added tower upgrades and selling.
- Added ten JSON-configured waves and victory conditions.
- Updated sidebar controls and gameplay tests.

### 0.2.0

- Added Arrow Tower, placement previews, targeting and projectile combat.
- Added purchasing, gold rewards and combat integration tests.

### 0.1.0

- Established game architecture, maps, enemy movement and spawning.
- Added CI, code coverage and Dependabot.

## License

A project license has not yet been selected. Public availability of the repository does not grant an open-source license. The owner should explicitly select a project license before public release. Third-party components retain their own licenses; see `THIRD_PARTY_NOTICES.md`. Verify all required notices and corresponding-source obligations before distributing binaries.
