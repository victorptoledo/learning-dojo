---
from: python
status: draft
concept: "Packages and code quality"
from_way: "pip or uv with pyproject.toml, version specifiers like ~=, uv.lock, ruff for linting and formatting."
native_way: "npm or pnpm with semver ranges and a lockfile, ESLint and Prettier (or Biome as the all-in-one)."
sensei_tip: "ruff is to Python what Biome is to JavaScript: one fast tool for linting and formatting. ~=1.4 in Python is close to ^1.4 in npm."
---

| Python | Frontend |
| --- | --- |
| `pyproject.toml` | `package.json` |
| `uv.lock` | `pnpm-lock.yaml` |
| `uv sync --frozen` | `pnpm install --frozen-lockfile` |
| ruff check | ESLint, Oxlint |
| ruff format | Prettier, Biome |
