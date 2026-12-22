"""Verify version alignment and optionally inspect the Windows release archive."""

import argparse
import ast
import hashlib
import re
import tomllib
from pathlib import Path
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "2.1.0"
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
    version_tuple = r"\s*,\s*".join((*VERSION.split("."), "0"))
    for key in ("filevers", "prodvers"):
        pattern = rf"{key}\s*=\s*\(\s*{version_tuple}\s*\)"
        require(re.search(pattern, windows), f"Incorrect Windows {key}.")
    for key in ("FileVersion", "ProductVersion"):
        pattern = rf"""StringStruct\(['"]{key}['"],\s*['"]{re.escape(VERSION)}['"]\)"""
        require(re.search(pattern, windows), f"Incorrect Windows {key} string.")
    workflow = read(".github/workflows/release.yml")
    tag = f"v{VERSION}"
    for marker in (
        f"tags: ['{tag}']",
        f"refs/tags/{tag}",
        f"gh release create {tag}",
        f"release/{ARCHIVE}",
        "release/SHA256SUMS.txt",
        "--verify-tag --draft",
        f"Simple Tower Defense {tag}",
    ):
        require(marker in workflow, f"Missing release workflow marker: {marker}")
    require("v1.5.0" not in workflow and "v2.0.0" not in workflow, "Stale release workflow tag.")
    require("release/*" not in workflow, "Release workflow must select the exact assets.")
    build = read("tools/build_release.py")
    require(f'if version != "{VERSION}":' in build, "Incorrect build version guard.")
    require(f"Version-{VERSION}" in read("README.md"), "Incorrect README version badge.")
    require(
        read("RELEASE_NOTES.md").partition("\n")[0] == f"# Simple Tower Defense {tag}",
        "Incorrect release notes title.",
    )


def required_bundle_files(root=ROOT):
    """Return the complete source data/artwork and shipped documentation inventory."""
    names = ["SimpleTowerDefense.exe", "README.md", "RELEASE_NOTES.md", "THIRD_PARTY_NOTICES.md"]
    extensions = {
        "assets": {".png", ".ico", ".wav"},
        "data": {".json"},
        "docs": {".md"},
        "examples": {".json"},
    }
    for folder, suffixes in extensions.items():
        directory = root / folder
        require(directory.is_dir(), f"Missing source directory: {folder}.")
        prefix = "_internal/" if folder in ("assets", "data") else ""
        names.extend(
            prefix + path.relative_to(root).as_posix()
            for path in sorted(directory.rglob("*"))
            if path.is_file() and path.suffix.lower() in suffixes
        )
    if (root / "LICENSE").is_file():
        names.append("LICENSE")
    return tuple(names)


def verify_zip_paths(bundle):
    """Reject ambiguous or unsafe member names before inspecting the inventory."""
    seen = set()
    for info in bundle.infolist():
        name = info.orig_filename
        parts = name.rstrip("/").split("/")
        require(
            parts[0] == "SimpleTowerDefense"
            and all(part not in ("", ".", "..") for part in parts)
            and ":" not in name
            and "\\" not in name,
            f"Unsafe archive member: {name}",
        )
        normalized = name.rstrip("/").casefold()
        require(normalized not in seen, f"Duplicate archive member: {name}")
        seen.add(normalized)


def verify_artifacts(directory):
    archive = directory / ARCHIVE
    manifest = (directory / "SHA256SUMS.txt").read_text(encoding="ascii").strip()
    match = re.fullmatch(r"([0-9a-fA-F]{64})\s+\*?(.+)", manifest)
    require(match and match[2] == ARCHIVE, "Checksum manifest must name the expected ZIP.")
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    require(digest == match[1].lower(), "Release ZIP checksum mismatch.")
    with ZipFile(archive) as bundle:
        verify_zip_paths(bundle)
        names = set(bundle.namelist())
        base = "SimpleTowerDefense/"
        for name in required_bundle_files():
            require(base + name in names, f"Missing packaged {name}.")
            require(bundle.getinfo(base + name).file_size > 0, f"Empty packaged {name}.")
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
