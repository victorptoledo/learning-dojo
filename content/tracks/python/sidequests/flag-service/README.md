# Sidequest: Feature flag service

Teams ship code switched off and turn it on for some users first: QA accounts, one country,
then 25% of everyone. Build `flagship`, the package that decides, in the folder `flagship/`:

```toml
[flags.new-checkout]
variants = { on = true, off = false }
default = "off"
rollout = { on = 25, off = 75 }

[[flags.new-checkout.rules]]
attribute = "country"
op = "in"
value = ["BR", "PT"]
variant = "on"
```

It grows in five stages: the rules, a configuration file that reports every problem at once,
a command line tool, an HTTP service that reloads its flags without a restart, and the
packaging that lets anyone install it and run `flags`.

- The modules, classes and functions the tests call are fixed by each stage's statement;
  the helpers are yours.
- `uv run pytest` (or `python -m pytest`) runs your own tests in `tests/`. The checks run
  offline with the standard library, FastAPI and Pydantic.
- The dojo also runs ruff on your modules. Type hints everywhere: `uv run mypy --strict
  flagship` is a good habit, though the dojo does not run it.

When you are done, `[A]` copies a review prompt: ask an AI about your design.
