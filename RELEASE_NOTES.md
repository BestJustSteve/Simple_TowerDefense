# Simple Tower Defense v1.2.0 — Endless Survival Mode

Choose Classic or Endless before selecting any of five battlefields and four difficulties. Classic retains ten-wave gameplay. Endless scales enemy health, unlocks archetypes progressively and introduces bosses every fifth wave. Mode-aware checkpoints and independent survival records preserve existing Classic data. Ten additional tests and a packaged survival checkpoint smoke test are included.

## Windows x64

Extract the entire distribution ZIP and run `SimpleTowerDefense.exe`. Keep `_internal` alongside the executable. Verify SHA-256 against `SHA256SUMS.txt`. The executable is unsigned. Publish only after full regression, Windows packaging and license validation.

## Compatibility

Existing schema-1 checkpoints default to Classic. Both modes share one save slot. Older releases do not understand Endless checkpoints; back up player data before downgrading.
