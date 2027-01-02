"""Build the zip that runs the dojo on Windows without Rust. It is written to target/package/.

    python packaging/package.py

It packs the last commit, so commit first. On Windows it also extracts the zip and starts the
packed dojo, to prove that it works away from the repository.
"""
import argparse
import io
import json
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "target" / "package"
WINDOWS = Path("packaging", "windows")
LICENSE_NAMES = ("LICENSE", "LICENCE", "COPYING", "NOTICE", "COPYRIGHT", "UNLICENSE")
# Explorer cannot extract a path of 260 characters or more. This leaves room for
# C:\Users\<20 characters>\Downloads\learning-dojo-<version>\.
LONGEST_PATH = 195


def run(*command, **options):
    return subprocess.run(command, cwd=ROOT, check=True, **options)


def output(*command):
    return run(*command, stdout=subprocess.PIPE).stdout


def build(target):
    """A release build in its own folder, so it does not undo the cache of daily builds."""
    env = dict(os.environ)
    env.pop("CARGO_ENCODED_RUSTFLAGS", None)
    # Without this the exe needs the Visual C++ runtime, which not every PC has.
    env["RUSTFLAGS"] = "-C target-feature=+crt-static"
    run("cargo", "build", "--release", "--locked", "--bin", "dojo", "--target", target,
        "--target-dir", str(OUT / "build"), env=env)
    return OUT / "build" / target / "release" / "dojo.exe"


def third_party_licenses(metadata):
    """The licences of the libraries compiled into the exe ask for their text to go with it."""
    packages, texts = [], {}
    for package in sorted(metadata["packages"], key=lambda p: (p["name"], p["version"])):
        if package["source"] is None:
            continue
        name = f"{package['name']} {package['version']}"
        packages.append(f"{name}: {package['license'] or 'see its licence file'}")
        for path in sorted(Path(package["manifest_path"]).parent.iterdir()):
            if path.is_file() and path.name.upper().startswith(LICENSE_NAMES):
                text = path.read_text(encoding="utf-8", errors="replace").strip()
                texts.setdefault(text, []).append(name)
    parts = ["Libraries used by the Learning Dojo\n\n" + "\n".join(packages)]
    for text, names in texts.items():
        parts.append(", ".join(names) + "\n\n" + text)
    return ("\n\n" + "=" * 80 + "\n\n").join(parts) + "\n"


def write_zip(path, exe, metadata, version):
    commit = output("git", "rev-parse", "--short", "HEAD").decode().strip()
    start = (ROOT / WINDOWS / "START-HERE.txt").read_text(encoding="utf-8")
    start = start.format(version=version, commit=commit)
    # `git archive` takes only committed files and applies the line ends of .gitattributes:
    # the katas need LF inside their containers.
    course = output("git", "archive", "--format=zip", "HEAD", "content", "runner-images", "LICENSE")
    with (
        zipfile.ZipFile(io.BytesIO(course)) as source,
        zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as target,
    ):
        target.write(exe, "dojo.exe")
        for name, text in {
            "START-HERE.txt": start,
            "dojo.cmd": (ROOT / WINDOWS / "dojo.cmd").read_text(encoding="utf-8"),
            "THIRD-PARTY-LICENSES.txt": third_party_licenses(metadata),
        }.items():
            target.writestr(name, text.replace("\n", "\r\n"))
        for entry in source.infolist():
            if len(entry.filename) > LONGEST_PATH:
                raise SystemExit(f"path too long for Explorer to extract: {entry.filename}")
            if not entry.is_dir():
                target.writestr(entry, source.read(entry))


def smoke_test(path):
    """Starts the packed dojo from another folder, as someone who only has the zip."""
    with tempfile.TemporaryDirectory() as folder:
        with zipfile.ZipFile(path) as package:
            package.extractall(folder)
        launcher = str(Path(folder, "dojo.cmd"))
        subprocess.run([launcher, "content", "validate", "--strict"], cwd=Path.home(), check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--target", default="x86_64-pc-windows-msvc", help="Rust target to build")
    target = parser.parse_args().target

    if output("git", "status", "--porcelain", "--untracked-files=no").strip():
        raise SystemExit("There are changes that are not committed. Commit them first.")
    exe = build(target)
    metadata = json.loads(
        output("cargo", "metadata", "--format-version=1", "--locked", "--filter-platform", target)
    )
    version = next(p["version"] for p in metadata["packages"] if p["name"] == "dojo-app")
    path = OUT / f"learning-dojo-{version}.zip"
    write_zip(path, exe, metadata, version)
    if os.name == "nt":
        smoke_test(path)
    print(f"{path} ({path.stat().st_size / 1_000_000:.0f} MB)")


if __name__ == "__main__":
    main()
