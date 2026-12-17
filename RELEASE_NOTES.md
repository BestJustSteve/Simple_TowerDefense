# Simple Tower Defense v1.5.0 — Achievements and Detailed Statistics

- Seventeen persistent achievements across combat, construction, economy, survival, Campaign and custom maps.
- New Statistics / Achievements dashboard, seven per-tower summaries, and paged custom-map records.
- Lifetime counters aggregate completed runs; checkpointed counters preserve progress when continuing.
- Unique run identifiers prevent duplicate aggregation of v1.5.0 checkpoints.
- Existing records can qualify for Campaign and built-in Endless milestones; historical lifetime counts are not reconstructed.
- Fifteen new regression cases and expanded Windows smoke testing.

## Installation

Extract the entire Windows x64 ZIP and run `SimpleTowerDefense.exe`. Keep `_internal` with it. Verify `SHA256SUMS.txt` and back up the local player data directory before upgrading.

## Compatibility and limitations

Existing Classic, Endless, Campaign and custom-map checkpoints retain their existing schema. Older checkpoints without counters start with fresh statistics. Lifetime totals include only completed runs; unfinished runs that are abandoned or restarted are excluded. Achievements do not grant combat bonuses. Statistics are local and separate from existing records. The executable remains unsigned. Publish only after source, Windows and CI validation.
