# v2.1.0 release checklist

Complete on Windows x64 with Python 3.12 before publishing. Do not mark a step as passed without actually performing it.

## Source validation

- [ ] Phase 8.6 merged into development/v2.1.0; clean working tree.
- [ ] Version patch applied; review Git diff, version metadata (2.1.0 / 2,1,0,0) and release notes.
- [ ] Dependency check, Ruff lint and format, full Pytest (472 expected) and coverage pass.
- [ ] python tools/verify_release.py passes.
- [ ] Gameplay probes, balance audit and rendering/targeting benchmarks complete; review documented limitations.
- [ ] Both Windows and Ubuntu CI jobs pass.

## Interactive validation (isolated save directory)

- [ ] All ten built-in maps load in Classic and Endless; test single, dual and triple routes, victory, defeat and restart.
- [ ] All five environments show appropriate artwork and decoration; particles freeze on pause.
- [ ] Campaign stages 1–10 unlock sequentially; existing five-stage veterans can play stage 6.
- [ ] Records pagination and mode cycling work; achievements, statistics, preferences and progress survive restart.
- [ ] Purchase/upgrade/specialize/sell towers, test tuned combat values and both branches for each tower.
- [ ] Window resizing, fullscreen, letterbox clicks, F10/F11, sound and volume.
- [ ] Custom map editor theme changes, artwork/grid views, route validation, import/export and custom waves.
- [ ] Save/continue a new battlefield and a themed custom map with multiple routes and custom waves.
- [ ] Stress-test large waves at 1x and 3x; use F3 diagnostics and review measured performance.
- [ ] With a COPY of v2.0.0 player saves, verify checkpoint, records, settings, statistics, achievements and custom maps; verify previously invested tower gold.
- [ ] With synthetic schema-1 fixtures from examples/legacy_saves, verify migration and exact backups.
- [ ] Confirm corrupted or future-schema saves are rejected without replacement.
- [ ] Verify normal player data has not been modified during isolated testing.

## Distribution

- [ ] Build using python tools/build_release.py; packaged smoke test passes.
- [ ] Run python tools/verify_release.py --artifacts against the v2.1.0 archive and checksum.
- [ ] Launch extracted ZIP interactively; test an isolated save, display, audio, themes and custom editor.
- [ ] Inspect executable FileVersion/ProductVersion (2.1.0).
- [ ] Test on a Windows x64 machine without Python installed.
- [ ] Owner selects/validates project license and verifies bundled license and corresponding-source obligations.
- [ ] Merge release PR into development/v2.1.0, then integrate into main; verify CI.
- [ ] Confirm tag v2.1.0 does not already exist locally or remotely; tag the validated main commit and push just that tag.
- [ ] Windows Release workflow produces a draft with Simple_TowerDefense_v2.1.0_Windows_x64.zip and SHA256SUMS.txt only.
- [ ] Download draft assets, verify checksum and archive inventory, and confirm release notes and Windows version.
- [ ] Publish intentionally after review; keep v1.5.0 and v2.0.0 tags/releases untouched.

Record results, environment and any known issues. A successful headless source or packaged smoke test alone does not establish interactive gameplay quality, Windows performance, license compliance or clean-machine operation.
