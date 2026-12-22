"""Build, smoke-test and archive the Windows x64 distribution."""

import hashlib
import importlib.metadata
import platform
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "SimpleTowerDefense"


def main() -> None:
    if sys.platform != "win32" or platform.machine().lower() not in ("amd64", "x86_64"):
        raise SystemExit("Build on Windows x64 with 64-bit Python.")
    if sys.maxsize <= 2**32:
        raise SystemExit("64-bit Python is required.")
    metadata = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = metadata["project"]["version"]
    if version != "2.1.0":
        raise SystemExit("Update the build version metadata before building a different version.")
    from verify_release import verify_metadata

    from simple_tower_defense.settings import VERSION

    if VERSION != version:
        raise SystemExit("Package and application versions differ.")
    verify_metadata(ROOT)
    output = ROOT / "release"
    output.mkdir(exist_ok=True)
    work = ROOT / "build" / "release"
    work.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            "--onedir",
            "--windowed",
            "--noupx",
            "--name",
            NAME,
            "--paths",
            str(ROOT / "src"),
            "--distpath",
            str(work / "dist"),
            "--workpath",
            str(work / "work"),
            "--specpath",
            str(work),
            "--add-data",
            f"{ROOT / 'assets'}:assets",
            "--add-data",
            f"{ROOT / 'data'}:data",
            "--icon",
            str(ROOT / "assets/images/app_icon.ico"),
            "--version-file",
            str(ROOT / "tools/version_info.txt"),
            str(ROOT / "tools/release_launcher.py"),
        ],
        cwd=ROOT,
        check=True,
    )
    bundle = work / "dist" / NAME
    with tempfile.TemporaryDirectory() as temp:
        marker = Path(temp) / "smoke.txt"
        subprocess.run(
            [str(bundle / f"{NAME}.exe"), "--smoke-test", str(marker)],
            cwd=temp,
            timeout=120,
            check=True,
        )
        if not marker.is_file() or marker.read_text(encoding="utf-8") != "OK":
            raise RuntimeError("Packaged smoke test did not complete.")
    for name in ("README.md", "RELEASE_NOTES.md", "THIRD_PARTY_NOTICES.md", "LICENSE"):
        if (ROOT / name).is_file():
            shutil.copy2(ROOT / name, bundle / name)
    for directory in ("docs", "examples"):
        shutil.copytree(ROOT / directory, bundle / directory, dirs_exist_ok=True)
    for package in ("pygame", "pyinstaller", "pyinstaller-hooks-contrib"):
        dist = importlib.metadata.distribution(package)
        for item in dist.files or ():
            prefixes = ("license", "copying", "notice")
            if any(part.lower().startswith(prefixes) for part in item.parts):
                source = Path(dist.locate_file(item))
                if source.is_file():
                    dest = bundle / "licenses" / package / Path(*item.parts)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, dest)
    python_license = Path(sys.base_prefix) / "LICENSE.txt"
    if python_license.is_file():
        dest = bundle / "licenses" / "python" / "LICENSE.txt"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(python_license, dest)
    basename = f"Simple_TowerDefense_v{version}_Windows_x64"
    archive = Path(shutil.make_archive(str(output / basename), "zip", bundle.parent, bundle.name))
    with archive.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    (output / "SHA256SUMS.txt").write_text(f"{digest}  {archive.name}\n", encoding="ascii")
    print(archive)
    print("Packaged smoke test passed.")


if __name__ == "__main__":
    main()
