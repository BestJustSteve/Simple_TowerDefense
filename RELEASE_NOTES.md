# Simple Tower Defense v1.3.0 — Campaign Progression

## Highlights

- New Campaign mode: five sequential battlefields and seven progressively unlocked towers.
- Earn one to three stars per victory based on remaining lives. Best ratings determine XP and player level.
- Independent Campaign records, campaign map summaries, and wave-boundary checkpoints.
- Classic and Endless remain unrestricted; existing checkpoints and preferences are preserved by design.
- Eleven new regression tests and campaign coverage in the packaged smoke test.
- Retains the v1.2.0 lightning arc rendering fix.

## Download and play

Download `Simple_TowerDefense_v1.3.0_Windows_x64.zip` and `SHA256SUMS.txt` from GitHub Releases, verify the SHA-256 hash, extract the full folder, and launch `SimpleTowerDefense.exe`. Windows x64; no Python installation needed. The executable is unsigned.

## Compatibility and limitations

All three modes share a single wave-boundary checkpoint slot. Campaign data is stored alongside other records, with separate keys. Older versions cannot restore Campaign checkpoints. XP is derived from best stage ratings; repeat victories do not farm XP. Difficulty and unlock pacing require playtesting. Publish only after source tests, Windows build, smoke tests, manual validation and license review succeed.
