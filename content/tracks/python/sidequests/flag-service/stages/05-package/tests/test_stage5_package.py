"""Stage 5 contract: a package others can install and run."""

import subprocess
import sys
import tomllib
from pathlib import Path

import flagship
from flagship.cli import main

ROOT = Path(__file__).resolve().parent.parent


def project():
    with open(ROOT / "pyproject.toml", "rb") as file:
        return tomllib.load(file)


def test_the_project_metadata():
    meta = project()["project"]
    assert meta["name"] == "flagship"
    version = meta["version"]
    parts = version.split(".")
    assert len(parts) == 3 and all(part.isdigit() for part in parts), version
    assert int(parts[0]) >= 1, "a published API starts at 1.0.0"
    assert meta["requires-python"] == ">=3.15"
    assert meta.get("description")
    names = sorted(dep.split(">")[0].split("=")[0].split("<")[0].strip()
                   for dep in meta["dependencies"])
    assert names == ["fastapi", "pydantic"]
    assert all(any(op in dep for op in (">=", "~=", "==")) for dep in meta["dependencies"])


def test_the_command_is_an_entry_point():
    assert project()["project"]["scripts"] == {"flags": "flagship.cli:main"}


def test_a_build_backend_is_declared():
    build = project()["build-system"]
    assert build["build-backend"] == "hatchling.build"
    assert any(req.startswith("hatchling") for req in build["requires"])


def test_test_tools_are_a_dev_group_not_dependencies():
    meta = project()
    dev = " ".join(meta["dependency-groups"]["dev"])
    assert "pytest" in dev and "httpx" in dev
    assert not any("pytest" in dep for dep in meta["project"]["dependencies"])


def test_the_package_is_typed():
    assert (ROOT / "flagship" / "py.typed").is_file()


def test_the_version_comes_from_the_installed_metadata():
    from importlib.metadata import PackageNotFoundError, version

    try:
        installed = version("flagship")
    except PackageNotFoundError:
        installed = "0+unknown"
    assert flagship.__version__ == installed


def test_flags_version(capsys):
    assert main(["--version"]) == 0
    assert capsys.readouterr().out == f"flags {flagship.__version__}\n"


def test_python_dash_m_runs_the_command(tmp_path):
    path = tmp_path / "flags.toml"
    path.write_text('[flags.a]\nvariants = { x = 1 }\ndefault = "x"\n', encoding="utf-8")
    ok = subprocess.run([sys.executable, "-m", "flagship", "check", str(path)], cwd=ROOT,
                        capture_output=True, text=True, timeout=60)
    assert (ok.returncode, ok.stdout) == (0, "ok: 1 flag\n")
    bad = subprocess.run([sys.executable, "-m", "flagship", "eval", str(path), "b"], cwd=ROOT,
                         capture_output=True, text=True, timeout=60)
    assert (bad.returncode, bad.stderr) == (2, "error: no flag 'b'\n")
