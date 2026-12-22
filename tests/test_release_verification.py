"""Release metadata and archive checks without building an executable."""

import hashlib
import runpy
from pathlib import Path
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = runpy.run_path(str(ROOT / "tools/verify_release.py"))
ARCHIVE = TOOLS["ARCHIVE"]
BASE = "SimpleTowerDefense/"


def fixture_archive(directory, missing=None):
    names = (
        "SimpleTowerDefense.exe",
        "README.md",
        "RELEASE_NOTES.md",
        "THIRD_PARTY_NOTICES.md",
        "_internal/assets/images/grass.png",
        "_internal/assets/sounds/sound.wav",
        "_internal/data/maps/level_01.json",
    )
    path = directory / ARCHIVE
    with ZipFile(path, "w") as archive:
        for name in names:
            if name != missing:
                archive.writestr(BASE + name, b"synthetic content")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    (directory / "SHA256SUMS.txt").write_text(f"{digest}  {ARCHIVE}\n", encoding="ascii")
    return path


def test_release_metadata():
    TOOLS["verify_metadata"](ROOT)


def test_release_archive(tmp_path):
    fixture_archive(tmp_path)
    TOOLS["verify_artifacts"](tmp_path)


def test_checksum_mismatch(tmp_path):
    path = fixture_archive(tmp_path)
    path.write_bytes(path.read_bytes() + b"changed")
    with pytest.raises(ValueError, match="checksum mismatch"):
        TOOLS["verify_artifacts"](tmp_path)


def test_missing_packaged_release_notes(tmp_path):
    fixture_archive(tmp_path, missing="RELEASE_NOTES.md")
    with pytest.raises(ValueError, match="Missing packaged RELEASE_NOTES.md"):
        TOOLS["verify_artifacts"](tmp_path)


def test_wrong_manifest_filename(tmp_path):
    fixture_archive(tmp_path)
    manifest = tmp_path / "SHA256SUMS.txt"
    manifest.write_text(manifest.read_text(encoding="ascii").replace(ARCHIVE, "other.zip"))
    with pytest.raises(ValueError, match="expected ZIP"):
        TOOLS["verify_artifacts"](tmp_path)
