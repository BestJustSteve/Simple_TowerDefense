"""Verify version alignment and optionally inspect the Windows release archive."""

import argparse
import ast
import hashlib
import re
import tomllib
from pathlib import Path
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "2.0.0"
ARCHIVE = f"Simple_TowerDefense_v{VERSION}_Windows_x64.zip"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_metadata(root):
    def read(path):
        return (root / path).read_text(encoding="utf-8-sig")

    package = tomllib.loads(read("pyproject.toml"))["project"]
    require(package["version"] == VERSION, "Incorrect pyproject version.")
    settings = ast.parse(read("src/simple_tower_defense/settings.py"))
    versions = [
        ast.literal_eval(node.value)
        for node in settings.body
        if (
            isinstance(node, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "VERSION" for t in node.targets)
        )
        or (
            isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and node.target.id == "VERSION"
        )
    ]
    require(versions == [VERSION], "Incorrect application VERSION.")
    windows = read("tools/version_info.txt")
    for key in ("filevers", "prodvers"):
        pattern = rf"{key}\s*=\s*\(\s*2,\s*0,\s*0,\s*0\s*\)"
        require(re.search(pattern, windows), f"Incorrect Windows {key}.")
    for key in ("FileVersion", "ProductVersion"):
        pattern = rf"""StringStruct\(['"]{key}['"],\s*['"]2\.0\.0['"]\)"""
        require(re.search(pattern, windows), f"Incorrect Windows {key} string.")
    workflow = read(".github/workflows/release.yml")
    for marker in ("v2.0.0", "refs/tags/v2.0.0", "gh release create v2.0.0"):
        require(marker in workflow, f"Missing release workflow marker: {marker}")
    require("v1.5.0" not in workflow, "Stale release workflow tag.")
    build = read("tools/build_release.py")
    require(VERSION in build and "1.5.0" not in build, "Incorrect build version guard.")
    require("Version-2.0.0" in read("README.md"), "Incorrect README version badge.")
    require("v2.0.0" in read("RELEASE_NOTES.md"), "Incorrect release notes.")


def verify_artifacts(directory):
    archive = directory / ARCHIVE
    manifest = (directory / "SHA256SUMS.txt").read_text(encoding="ascii").strip()
    match = re.fullmatch(r"([0-9a-fA-F]{64})\s+\*?(.+)", manifest)
    require(match and match[2] == ARCHIVE, "Checksum manifest must name the expected ZIP.")
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    require(digest == match[1].lower(), "Release ZIP checksum mismatch.")
    with ZipFile(archive) as bundle:
        names = set(bundle.namelist())
        base = "SimpleTowerDefense/"
        for name in (
            "SimpleTowerDefense.exe",
            "README.md",
            "RELEASE_NOTES.md",
            "THIRD_PARTY_NOTICES.md",
        ):
            require(base + name in names, f"Missing packaged {name}.")
        for prefix in (
            "_internal/assets/images/",
            "_internal/assets/sounds/",
            "_internal/data/maps/",
        ):
            require(
                any(n.startswith(base + prefix) and not n.endswith("/") for n in names),
                f"Missing packaged {prefix}.",
            )
        require(bundle.testzip() is None, "Release ZIP contains damaged files.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifacts", action="store_true")
    parser.add_argument("--directory", type=Path, default=ROOT / "release")
    args = parser.parse_args()
    try:
        verify_metadata(ROOT)
        print(f"Release metadata: {VERSION} OK")
        if args.artifacts:
            verify_artifacts(args.directory)
            print("Windows archive structure and SHA-256: OK")
    except (OSError, ValueError, KeyError, SyntaxError, BadZipFile) as error:
        parser.exit(1, f"Release verification failed: {error}\n")


if __name__ == "__main__":
    main()
