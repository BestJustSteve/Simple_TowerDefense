# v2.0.0 release checklist

Complete on Windows x64 with Python 3.12, before publishing.

## Source validation

- [ ] Phase 7.9 merged into development/v2.0.0; all 310 previous tests pass.
- [ ] Version patch applied exactly once; review Git diff.
- [ ] Dependency check, Ruff lint and format, full Pytest and coverage pass.
- [ ] python tools/verify_release.py passes.
- [ ] Benchmarks agree with reference targeting; balance report completes.
- [ ] Both Windows and Ubuntu CI jobs pass.

## Interactive validation (isolated save directory)

- [ ] All five built-in maps load; Classic victory and defeat; restart.
- [ ] Endless progresses beyond wave 10; enemy abilities and lightning effects work.
- [ ] Campaign progression, tower unlocks, records, achievements and stats survive restart.
- [ ] Purchase/upgrade/specialize/sell towers, test both branches for each tower.
- [ ] Window resizing, fullscreen, letterbox clicks, F10/F11, sound and volume.
- [ ] Two- and four-route custom maps, import/export, custom wave editor, wave-boundary resume.
- [ ] Stress-test a large wave at 1x and 3x; review diagnostics.
- [ ] With a COPY of v1.5.0 saves, verify checkpoint, records, settings, statistics and maps; check exact schema-1 backups and schema-2 saves.
- [ ] Confirm corrupted or future-schema saves are rejected without replacement.
- [ ] Verify normal player data has not been modified during isolated testing.

## Distribution

- [ ] Build using python tools/build_release.py; packaged smoke test passes.
- [ ] Run python tools/verify_release.py --artifacts.
- [ ] Launch extracted ZIP interactively; test an isolated save and audio/display.
- [ ] Test on a Windows x64 machine without Python installed.
- [ ] Owner selects/validates project license and verifies bundled license and corresponding-source obligations.
- [ ] Merge release PR into integration branch, then integrate into main; verify CI.
- [ ] Confirm tag v2.0.0 does not already exist; tag the validated main commit and push.
- [ ] Windows Release workflow produces draft with ZIP and SHA256SUMS.txt.
- [ ] Download draft assets, verify checksum, and confirm the release notes and Windows version.
- [ ] Publish intentionally after review; keep v1.5.0 tag/release untouched.

Record results, environment and any known issues. A successful headless smoke test alone does not establish interactive gameplay quality or performance.
