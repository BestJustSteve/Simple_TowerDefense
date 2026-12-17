# Simple Tower Defense v1.4.0 — Custom Map Editor

Design your own battlefields with a graphical waypoint editor. Name maps, set starting resources, save and load designs, share JSON files, and play custom maps in Classic or Endless mode.

- Validated orthogonal routes on a 26 × 16 battlefield.
- Local map library with immutable content-derived identifiers.
- Import JSON maps and export saved files by copying them.
- Custom checkpoints retain the exact saved map revision.
- Existing built-in modes, Campaign unlocks and lightning fix remain unchanged.
- Sixteen additional regression cases and extended packaged smoke testing.

## Windows installation

Extract the complete Windows x64 ZIP and run SimpleTowerDefense.exe. Keep _internal alongside the executable. Verify SHA256SUMS.txt. Back up the existing local save directory before upgrading.

## Limitations

Custom maps have one non-intersecting path and use existing wave rules. Campaign remains limited to built-in maps. Custom records are stored locally but not shown in the existing Records screen. The executable is unsigned. Publish only after local and CI validation.
