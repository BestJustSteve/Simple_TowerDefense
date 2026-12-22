"""Release metadata and archive checks without building an executable."""

import hashlib
import runpy
import shutil
from pathlib import Path
from zipfile import ZipFile, ZipInfo

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = runpy.run_path(str(ROOT / "tools/verify_release.py"))
ARCHIVE = TOOLS["ARCHIVE"]
BASE = "SimpleTowerDefense/"


def fixture_archive(directory, missing=None, empty=None, extra=None):
    names = TOOLS["required_bundle_files"]()
    path = directory / ARCHIVE
    with ZipFile(path, "w") as archive:
        for name in names:
            if name != missing:
                archive.writestr(BASE + name, b"" if name == empty else b"synthetic content")
        if extra:
            # Preserve deliberately malformed names even on Windows.
            member = ZipInfo(extra)
            member.filename = extra
            archive.writestr(member, b"extra")

    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    (directory / "SHA256SUMS.txt").write_text(
        f"{digest}  {ARCHIVE}\n",
        encoding="ascii",
    )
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


@pytest.mark.parametrize(
    "missing",
    [
        "_internal/data/maps/level_10.json",
        "_internal/data/waves_level_10.json",
        "_internal/assets/images/decoration_volcanic_wasteland_obsidian.png",
        "_internal/assets/images/frozen_highlands_grass_0.png",
        "docs/PHASE_8_6_BALANCE_REPORT.md",
        "examples/themes/desert.json",
    ],
)
def test_missing_required_expansion_file(tmp_path, missing):
    fixture_archive(tmp_path, missing=missing)
    with pytest.raises(ValueError, match="Missing packaged"):
        TOOLS["verify_artifacts"](tmp_path)


@pytest.mark.parametrize(
    "extra",
    [
        "../outside.txt",
        BASE + "../outside.txt",
        BASE + "bad\\path.txt",
        BASE + "readme.md",
    ],
)
def test_unsafe_or_ambiguous_archive_member(tmp_path, extra):
    fixture_archive(tmp_path, extra=extra)
    with pytest.raises(ValueError, match="Unsafe archive member|Duplicate archive member"):
        TOOLS["verify_artifacts"](tmp_path)


def test_empty_required_member(tmp_path):
    fixture_archive(tmp_path, empty="SimpleTowerDefense.exe")
    with pytest.raises(ValueError, match="Empty packaged"):
        TOOLS["verify_artifacts"](tmp_path)


@pytest.mark.parametrize(
    ("filename", "old", "new", "error"),
    [
        ("tools/version_info.txt", "(2,1,0,0)", "(2,0,0,0)", "Incorrect Windows"),
        (".github/workflows/release.yml", "v2.1.0", "v2.0.0", "workflow marker"),
        (".github/workflows/release.yml", "release/SHA256SUMS.txt", "release/*", "workflow marker"),
        (
            "RELEASE_NOTES.md",
            "# Simple Tower Defense v2.1.0",
            "# Simple Tower Defense v2.0.0",
            "Incorrect release notes title",
        ),
    ],
)
def test_stale_release_metadata(tmp_path, filename, old, new, error):
    for file in (
        "pyproject.toml",
        "src/simple_tower_defense/settings.py",
        "tools/version_info.txt",
        ".github/workflows/release.yml",
        "tools/build_release.py",
        "README.md",
        "RELEASE_NOTES.md",
    ):
        destination = tmp_path / file
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / file, destination)
    path = tmp_path / filename
    path.write_text(path.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        TOOLS["verify_metadata"](tmp_path)
