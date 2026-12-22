"""Inspect, migrate and explicitly recover save files with the game closed."""

import argparse
from pathlib import Path

from simple_tower_defense.core import custom_maps
from simple_tower_defense.core.save_migrations import SAVE_NAMES
from simple_tower_defense.core.save_store import Store


def inspect(store, names):
    valid = True
    for name in names:
        status, detail = store.status(name)
        print(f"{name}: {status}" + (f" ({detail})" if detail else ""))
        valid &= status not in ("invalid", "unsupported")
    return valid


def inspect_maps(store):
    directory = store.directory / "custom_maps"
    valid = invalid = 0
    for path in sorted(directory.glob("custom_*.json")):
        try:
            custom_maps.resolve(directory, path.name)
        except (OSError, ValueError, RecursionError) as error:
            print(f"Invalid custom map: {path.name}: {error}")
            invalid += 1
        else:
            valid += 1
    print(f"Custom maps: {valid} valid, {invalid} invalid (not modified)")
    return invalid == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, help="Override the normal save directory.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("status", "migrate"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--name", choices=SAVE_NAMES)
    listing = sub.add_parser("backups")
    listing.add_argument("name", choices=SAVE_NAMES)
    recovery = sub.add_parser("recover")
    recovery.add_argument("name", choices=SAVE_NAMES)
    recovery.add_argument("filename")
    recovery.add_argument("--confirm", action="store_true", help="Explicitly replace live data.")
    args = parser.parse_args()
    store = Store(args.directory)
    print(f"Save directory: {store.directory}")
    if args.command == "status":
        good = inspect(store, (args.name,) if args.name else SAVE_NAMES)
        maps_ok = inspect_maps(store)
        return 0 if good and maps_ok else 1
    if args.command == "migrate":
        names = (args.name,) if args.name else SAVE_NAMES
        if not inspect(store, names):
            print("Migration blocked; no selected document was changed.")
            return 1
        for name in names:
            if not store.migrate(name):
                print(f"Migration stopped at {name}: {store.last_error}")
                print("Earlier successful migrations remain backed up.")
                return 1
            print(f"{name}: {store.status(name)[0]}")
        return 0
    if args.command == "backups":
        for path in store.backups(args.name):
            print(path.name)
        return 0
    if not args.confirm:
        parser.error("Recovery replaces live data. Close the game and pass --confirm.")
    if not store.recover(args.name, args.filename):
        print(f"Recovery refused: {store.last_error}")
        return 1
    print("Restored exact backup bytes. Replaced live bytes were archived when present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
