"""Atomic, versioned player saves with explicit recovery and protected originals."""

import os
import re
import tempfile
from pathlib import Path

from simple_tower_defense.core import save_migrations as codec

ERRORS = (OSError, ValueError, TypeError, OverflowError, RecursionError)


def save_directory():
    override = os.environ.get("SIMPLE_TOWER_DEFENSE_SAVE_DIR")
    if override:
        return Path(override)
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_DATA_HOME")
    return (Path(base) if base else Path.home() / ".local/share") / "SimpleTowerDefense"


def read_bytes(path):
    with path.open("rb") as file:
        raw = file.read(codec.MAX_BYTES + 1)
    if len(raw) > codec.MAX_BYTES:
        raise ValueError("Save document exceeds 64 MiB; back it up manually.")
    return raw


def atomic_write(path, raw):
    """Write in the destination directory and replace only after flushing."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", dir=path.parent, delete=False) as file:
            temporary = Path(file.name)
            file.write(raw)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass


class Store:
    """Retain the original read/write/clear API; protection applies to all document kinds."""

    def __init__(self, directory=None):
        self.directory = Path(directory) if directory is not None else save_directory()
        self.last_error = ""

    def path(self, name):
        return self.directory / f"{codec.validate_name(name)}.json"

    @property
    def backup_directory(self):
        return self.directory / "backups"

    def _raw(self, name):
        try:
            return read_bytes(self.path(name))
        except FileNotFoundError:
            return None

    def _original(self, name, raw, tag):
        # Content-derived backup names retain exact source bytes without silent overwrite.
        path = self.backup_directory / f"{name}-{tag}-{codec.digest(raw)}.json"
        if path.exists():
            if read_bytes(path) != raw:
                raise ValueError("Existing original backup is inconsistent; save blocked.")
        else:
            atomic_write(path, raw)
        return path

    def _backup(self, name, raw, schema):
        if schema == 1:
            self._original(name, raw, "schema1")
        atomic_write(self.backup_directory / f"{name}-previous.json", raw)

    def status(self, name):
        """Return storage status without modifying any file."""
        try:
            raw = self._raw(name)
            if raw is None:
                return "missing", ""
            document = codec.decode(name, raw)
            return ("legacy" if document.schema == 1 else "current"), ""
        except codec.UnsupportedSchema as error:
            return "unsupported", str(error)
        except ERRORS as error:
            return "invalid", str(error)

    def read(self, name):
        self.last_error = ""
        try:
            raw = self._raw(name)
            return None if raw is None else codec.decode(name, raw).flat()
        except ERRORS as error:
            self.last_error = str(error)
            return None

    def write(self, name, data):
        self.last_error = ""
        try:
            raw = codec.encode(name, data)
            old = self._raw(name)
            if old is not None:
                document = codec.decode(name, old)
                if old == raw:
                    return True
                self._backup(name, old, document.schema)
            atomic_write(self.path(name), raw)
            return True
        except ERRORS as error:
            self.last_error = str(error)
            return False

    def clear(self, name):
        self.last_error = ""
        try:
            raw = self._raw(name)
            if raw is not None:
                document = codec.decode(name, raw)
                self._backup(name, raw, document.schema)
                self.path(name).unlink()
            return True
        except ERRORS as error:
            self.last_error = str(error)
            return False

    def migrate(self, name):
        """Explicitly upgrade a supported legacy document; no-op for current/missing."""
        self.last_error = ""
        status, detail = self.status(name)
        if status in ("current", "missing"):
            return True
        if status != "legacy":
            self.last_error = detail
            return False
        data = self.read(name)
        return data is not None and self.write(name, data)

    def backups(self, name):
        codec.validate_name(name)
        return sorted(
            path
            for path in self.backup_directory.glob(f"{name}-*.json")
            if path.is_file() and not path.is_symlink()
        )

    def recover(self, name, filename):
        """Explicitly restore exact supported backup bytes; archive current bytes first."""
        self.last_error = ""
        try:
            codec.validate_name(name)
            pattern = re.escape(name) + r"-(?:previous|(?:schema1|recovery)-[0-9a-f]{64})\.json"
            if not isinstance(filename, str) or not re.fullmatch(pattern, filename):
                raise ValueError("Select an exact backup filename for this save kind.")
            path = self.backup_directory / filename
            if path.is_symlink():
                raise ValueError("Symbolic link backups are not supported.")
            raw = read_bytes(path)
            if filename != f"{name}-previous.json" and codec.digest(raw) not in filename:
                raise ValueError("Backup content does not match its filename.")
            codec.decode(name, raw)
            old = self._raw(name)
            if old is not None and old != raw:
                self._original(name, old, "recovery")
            atomic_write(self.path(name), raw)
            return True
        except ERRORS as error:
            self.last_error = str(error)
            return False
