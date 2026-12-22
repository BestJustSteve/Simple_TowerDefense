# Save migrations and recovery (Phase 7.9)

Close the game before using these tools. The storage layer assumes a single writer;
it does not coordinate concurrent instances or synchronize cloud saves.

## Supported formats

Schema 1 is the existing flat JSON object with `"schema": 1`. It is read without
changing disk bytes. New writes and explicit migrations produce schema 2:

```text
schema: 2
kind: checkpoint | preferences | records | statistics
payload: original game data without schema
sha256: SHA-256 of canonical JSON of schema, kind and payload
```

Canonical JSON uses sorted keys, ASCII escaping, compact separators, UTF-8, and
finite numbers. The checksum detects accidental edits/corruption, not malicious
tampering or authenticity. The public Store.read API continues returning a flat
dictionary and the on-disk schema number. All legacy payload fields are preserved
when migrating, including unknown fields. Existing field defaults and gameplay
validation still apply. Migration checks storage integrity, not whether a
particular checkpoint can be played on the installed map or configuration.

Both formats reject malformed/non-object JSON, duplicate keys, nonfinite numbers,
invalid schema types and documents over 64 MiB. Schema 2 validates its exact
envelope, file kind and checksum. Unsupported schemas are never automatically
overwritten or cleared. Schema-1 documents have no embedded checksum or kind,
so valid-looking legacy corruption cannot always be detected.

## Safe upgrade process

1. Close all instances of Simple Tower Defense.
2. Copy the entire save directory to a separate location, including custom maps,
   wave import/export folders and any backups.
3. Use the test fixture before migrating real player data:

```powershell
$testDir = Join-Path ([System.IO.Path]::GetTempPath()) ("STD-79-" + [guid]::NewGuid())
Copy-Item .\examples\legacy_saves -Destination $testDir -Recurse
python tools/manage_saves.py --directory "$testDir" status
python tools/manage_saves.py --directory "$testDir" migrate
python tools/manage_saves.py --directory "$testDir" status
```

Initially all four files are legacy; after migration all four are current. The
legacy map remains untouched and valid. With the test directory selected via
SIMPLE_TOWER_DEFENSE_SAVE_DIR, launch the game and verify Continue, settings,
records, statistics and the custom map library. Restore the prior environment
variable when finished.

## Backups

- `backups/<name>-schema1-<SHA-256>.json` retains exact schema-1 source bytes.
- `backups/<name>-previous.json` stores the previous valid file, including before
  a successful clear. This is a single rolling backup per document, not history.
- `backups/<name>-recovery-<SHA-256>.json` archives replaced live data during
  explicit recovery, including corrupt or unsupported data.
- Backup creation must succeed before replacing or clearing a live document.
  Atomic replacement is per file; a multi-document CLI migration is not a
  transaction. A failure stops further migrations; earlier successful changes
  retain their backups.

## CLI

With the game closed, use:

```powershell
python tools/manage_saves.py status
python tools/manage_saves.py migrate
python tools/manage_saves.py backups checkpoint
python tools/manage_saves.py recover checkpoint checkpoint-previous.json --confirm
```

Use `--directory PATH` before the subcommand to operate on a separate copy.
Use `migrate --name preferences` to migrate one document. The migrate command
preflights all selected documents and stops if one is corrupt/unsupported.
Status verifies stored custom map content identifiers without modifying maps.

Recovery explicitly replaces one live file with the exact selected supported
backup bytes. It validates that backup first and archives the current bytes if
different. A legacy backup is restored as legacy, and migrates again on a
subsequent write. Recovery is deliberately not automatic: a rolling checkpoint
can belong to a completed run or to a different run, and independent records
and statistics backups may not represent the same point in time. Prefer a full
directory backup for consistent multi-file recovery. If no valid backup exists,
keep the damaged file and full directory backup before manually moving the
damaged file out of the active directory; the game cannot reconstruct lost data.

## Custom maps and downgrade

Custom maps and standalone wave files keep their existing formats. Content
identifiers, map names, legacy single/multi-route geometry, custom wave settings
and checkpoint references are unchanged. Do not rename or mutate saved maps.

Older releases do not understand schema-2 player documents. Before downgrading,
close the game and use an untouched pre-upgrade full save-directory copy in a
separate location. Do not launch old releases against schema-2 files; they may
silently ignore the new format and overwrite progress. Newer maps/features may
also be unsupported in older releases. No version tag or release metadata is
changed during Phase 7.9.
