Make `flagship` a package anyone can install with `uv tool install` or `pip install` and run
as `flags`. The tests read your `pyproject.toml` with `tomllib`.

- `[project]`: `name = "flagship"`, a version of three numbers starting at `1.0.0` (the API is
  now public), a `description`, `requires-python = ">=3.15"`, and `dependencies` with exactly
  FastAPI and Pydantic, each with a lower bound (`>=`).
- `[project.scripts]`: `flags = "flagship.cli:main"`. The installer writes a `flags`
  executable that calls `main()` and exits with what it returns.
- `[build-system]`: hatchling (`requires = ["hatchling..."]`,
  `build-backend = "hatchling.build"`). `uv build` makes the wheel and the sdist.
- pytest and httpx belong to the `dev` dependency group, never to `dependencies`: users of
  the package do not need them.
- `flagship/py.typed`, an empty file: it tells type checkers that the package's hints are
  meant to be used.
- `flagship/__main__.py`, so `python -m flagship check flags.toml` works like `flags`.
- `flagship.__version__` comes from the installed metadata
  (`importlib.metadata.version("flagship")`), and is `"0+unknown"` when the package is not
  installed (running from a checkout). Never write the version twice.
- `flags --version` prints `flags <version>` and returns 0.

Try it for real: `uv build`, then `uv tool install dist/flagship-1.0.0-py3-none-any.whl` and
`flags --version` from any folder.
