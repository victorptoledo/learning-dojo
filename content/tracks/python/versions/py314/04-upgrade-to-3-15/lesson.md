# Moving Python 3.14 Code to 3.15

Python 3.15 (October 2026) is the release the phases of this track teach. One change touches
almost every program that reads text: **UTF-8 is the default encoding** everywhere, also on
Windows. The rest is a short list of stricter APIs and removals. This lesson is a plan in small
steps, each easy to undo. It relies on the previous lessons of this folder and on Testing with
pytest (Intermediate).

## Step 1: run the tests on 3.15, still as a 3.14 project

```bash
uv python install 3.15
PYTHONWARNDEFAULTENCODING=1 uv run --python 3.15 pytest -W error::DeprecationWarning -W error::EncodingWarning
```

`PYTHONWARNDEFAULTENCODING=1` (or `python -X warn_default_encoding`) emits an `EncodingWarning` for each
`open()` without an encoding, which is exactly the code that changes behaviour.

## Step 2: the UTF-8 default (PEP 686)

`open(path)`, `Path.read_text()` and friends without an `encoding` now use UTF-8, whatever the
locale. Files written as UTF-8 by other tools now read correctly on Windows, but files in a legacy
code page (often `cp1252`) now fail with `UnicodeDecodeError` or show wrong letters.

- Name the encoding where the input is not UTF-8: `open(path, encoding="cp1252")`.
- `encoding="locale"` keeps the old behaviour on purpose, for files that really follow the
  machine's settings.
- `PYTHONUTF8=0` or `-X utf8=0` restores the old default for the whole process. Use it as a
  stopgap, not a fix.

## Step 3: stricter APIs

| Change in 3.15 | What to do |
| --- | --- |
| Every `sqlite3.connect()` parameter except `database` is keyword-only | `sqlite3.connect("app.db", timeout=10)` |
| `argparse`: with `add_argument("-f", "-foo")`, `dest` is now `foo` | Pass `dest=` explicitly to keep the old name |
| `datetime.strptime()` with `%d` and no year raises `ValueError` | Add the year to the format, or parse `f"{text}/2026"` |
| `base64.urlsafe_b64decode()` no longer requires padding | `padded=True` if you validated input with it |
| `unittest` `assertWarns` no longer swallows other warnings | Filter or assert the extra warnings |
| AST node constructors raise `TypeError` for missing or unknown fields | Pass every required field |

## Step 4: replace what was removed

| Removed in 3.15 | What to use |
| --- | --- |
| `http.server.CGIHTTPRequestHandler` and `--cgi` | A WSGI or ASGI server |
| `Loader.load_module()`, `zipimporter.load_module()` | `exec_module()` |
| `sre_compile`, `sre_constants`, `sre_parse` | `re` |
| `PurePath.is_reserved()` | `os.path.isreserved()` |
| `NamedTuple("Point", x=int, y=int)`; `TypedDict("TD")` with no fields | The class syntax |
| `typing.no_type_check_decorator`, `platform.java_ver()`, `glob.glob0()`/`glob1()` | Nothing, or `glob.glob(root_dir=...)` |

The `profile` module is deprecated for removal in 3.17; move profiling to `cProfile` or the new
`profiling` package.

## Step 5: raise the floor, then adopt

```toml
[project]
requires-python = ">=3.15"

[tool.ruff]
target-version = "py315"
```

Then adopt the new features one at a time: `lazy import` for heavy modules at the top of
command-line tools, `frozendict` instead of `MappingProxyType` or hand-written immutable maps,
`sentinel()` instead of `object()` defaults, and unpacking in comprehensions. Keep the explicit
encodings: they document the files.

## Summary

Test on 3.15 first with `EncodingWarning` on; name the encoding of every non-UTF-8 input; fix
`sqlite3.connect`, `argparse` `dest` and `strptime` formats; replace the removed APIs; raise
`requires-python` and ruff's target last, then adopt the 3.15 features.
