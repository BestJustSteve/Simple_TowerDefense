# Simple Tower Defense v2.0.0

A major gameplay, presentation, and reliability update to Simple Tower Defense.

## Highlights

- Redesigned original terrain, tower and enemy pixel artwork, contact shadows, connected road borders and clearer buttons.
- Resizable windows and aspect-ratio-preserving fullscreen, with saved display settings.
- Fourteen tower specializations: two mutually exclusive upgrade branches for each of the seven towers.
- Advanced enemy abilities: Guard shields, Tank slow resistance, Healer regeneration and Boss enrage.
- Map editor supports up to four independent routes; enemies alternate between routes.
- Custom Classic wave editor with ordered enemy groups, interval controls, duplication, previews and JSON import/export.
- Adaptive combat spatial queries, cached terrain, performance diagnostics and repeatable benchmark and balance tools.
- Versioned save documents with schema-1 compatibility, checksums, atomic writes, protected originals and explicit backup recovery.
- Refactored gameplay and rendering systems, expanded regression coverage and improved Windows release validation.

Classic, Endless, Campaign, achievements, statistics, custom maps, original sound effects and the five built-in battlefields remain available.

## Windows installation

Download the Windows x64 ZIP and SHA256SUMS.txt from this release. Compare the ZIP SHA-256 with the published manifest before extracting. Extract the entire ZIP and open SimpleTowerDefense/SimpleTowerDefense.exe. Keep the _internal directory beside the executable. Python is not required. The executable is unsigned; review its origin before running.

## Upgrading from v1.5.0

Close the game. Back up the entire %LOCALAPPDATA%\SimpleTowerDefense directory before starting v2.0.0 (or the directory selected by SIMPLE_TOWER_DEFENSE_SAVE_DIR). Legacy schema-1 documents remain readable and are migrated when written or explicitly migrated. Exact legacy originals are retained under backups/. The custom-map and wave JSON identity formats are unchanged. Schema-2 saves are not readable by versions that only support schema 1. To downgrade, use a separate, untouched pre-upgrade backup.

See the repository README and docs/SAVE_MIGRATIONS.md for recovery and compatibility instructions.

## Known limitations

- Single-slot, wave-boundary checkpoints rather than mid-wave snapshots.
- Display scales a fixed logical canvas; small windows reduce text size.
- Custom routes must be tile-disjoint; no shared route junctions.
- Custom waves apply to custom Classic maps.
- No installer or auto-updater; packaged release targets Windows x64.
- Specialization and advanced enemy tuning still benefit from real gameplay feedback.

Report reproducible issues through GitHub with the platform, game mode, map, wave and steps to reproduce. Do not attach private save data without reviewing it.
