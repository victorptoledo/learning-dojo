# Moving Python 3.12 Code to 3.13

Python 3.13 (October 2024) finishes the clean-up announced in PEP 594: **19 old modules are
gone**. Most code runs unchanged; the work is finding the imports of dead modules and a few
quiet behaviour changes. This lesson is a plan in small steps, each easy to undo. It relies on
the previous lessons of this folder and on Testing with pytest (Intermediate).

## Step 1: run the tests on 3.13, still as a 3.12 project

```bash
uv python install 3.13
uv run --python 3.13 pytest -W error::DeprecationWarning -W error::FutureWarning
```

An `ImportError` or `ModuleNotFoundError` at collection time usually means a removed module.

## Step 2: replace the removed modules

PEP 594 removed `aifc`, `audioop`, `cgi`, `cgitb`, `chunk`, `crypt`, `imghdr`, `mailcap`, `msilib`,
`nis`, `nntplib`, `ossaudiodev`, `pipes`, `sndhdr`, `spwd`, `sunau`, `telnetlib`, `uu` and
`xdrlib`. Also gone: `lib2to3` and the `2to3` tool, `tkinter.tix`, `locale.resetlocale()`, and
the `typing.io` and `typing.re` namespaces.

| Removed | What to use |
| --- | --- |
| `cgi` (`FieldStorage`, `parse_header`) | A web framework, `email.message.Message` for headers, `multipart` from PyPI |
| `imghdr`, `sndhdr` | `filetype` or Pillow from PyPI |
| `telnetlib` | `telnetlib3` or `Exscript` from PyPI |
| `crypt` | `hashlib`, or `bcrypt`/`argon2-cffi` for passwords |
| `pipes.quote` | `shlex.quote` |
| `uu` | `base64` |
| `lib2to3` | `ast`, or `libcst` and `parso` for code that keeps formatting |

Search the code and the dependencies (`pip show` or `uv tree`) before the tests do it for you;
an old library may import one of these deep inside.

## Step 3: check the behaviour changes

- **`pathlib.Path.glob("**")`** now returns files and folders; add a trailing slash,
  `glob("**/")`, to get folders only, as before.
- **`functools.partial` as a class attribute** emits a `FutureWarning`: a future release will
  bind it as a method. Wrap it in `staticmethod()` to keep the old behaviour.
- **`locals()`** in a function returns a new snapshot on each call (PEP 667). `exec()` and
  `eval()` that must change variables need an explicit namespace dict.
- **Docstrings** lose their common leading whitespace at compile time, which changes tests that
  compare `__doc__` exactly.
- **`ssl.create_default_context()`** sets `VERIFY_X509_STRICT` and `VERIFY_X509_PARTIAL_CHAIN`;
  old self-signed or malformed certificates may now fail.

## Step 4: raise the floor

```toml
[project]
requires-python = ">=3.13"

[tool.ruff]
target-version = "py313"
```

Now `warnings.deprecated`, `typing.TypeIs`, `copy.replace` and type parameter defaults
(`class Box[T = int]`) are available. Replace the backports from `typing_extensions` one at a
time.

## Optional: the free-threaded build

3.13 also ships an experimental build without the GIL (`python3.13t`,
`uv python install 3.13t`). It is a separate interpreter; C extensions must declare support,
or the GIL is turned back on. Try it in a branch for CPU-bound threaded code, not as part of the
upgrade. From 3.14 it is supported, no longer experimental.

## Summary

Test on 3.13 first; replace the 19 removed modules and `lib2to3`; fix `glob("**")`, `partial`
as a method and code that writes through `locals()`; raise `requires-python` and ruff's target
last.
