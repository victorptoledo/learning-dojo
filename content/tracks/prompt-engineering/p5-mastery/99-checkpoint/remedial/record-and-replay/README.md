# Record and Replay

Practice for *Prompt Release*. Tests that ask a real model are slow, expensive and sometimes red for no reason. A **cassette** helps: the first run asks the model and writes the answers into a file. All later runs read the file. And when somebody changes a prompt, the file has no answer for it, and the test says so. Write `cassette.py`.

**`request_key(request) -> str`**: the first 16 hex digits of the SHA-256 of the request as JSON, with `sort_keys=True`, `separators=(",", ":")` and `ensure_ascii=False`. A request is a dictionary, for example with `model`, `temperature` and `messages`. The key `metadata` at the top level does not count: it has the time and the name of the user.

**`class Cassette(path, mode, ask=None)`** with the modes:

| Mode | Known request | Unknown request |
| --- | --- | --- |
| `replay` | the recorded answer | `NotRecorded`. This mode is for the pipeline, and it never asks |
| `record` | the recorded answer | ask, and record |
| `refresh` | ask again and replace it, but only once in this run | ask, and record |

- `ask(request) -> str` is the model. `record` and `refresh` without it: `ValueError`. An unknown mode too.
- **`answer(request) -> str`**. An exception of `ask` is not recorded.
- `NotRecorded` has a text that helps: `no answer for 1a2b… (model small-1). Nearest: 3c4d…, it differs in messages, temperature`. Compare with all recorded requests: the nearest one has the fewest different top-level keys (without `metadata`; the same number: the smaller key). The names of the different ones are sorted. Without any recording, it ends after `(model small-1).`, and a request without a model says `model ?`.
- **`save()`** writes the file, and only when something has changed. It is JSON for people: `indent=2`, `ensure_ascii=False`, sorted by key, with a line break at the end: `{"<key>": {"request": {…}, "answer": "…"}}`. Leave out `metadata`: it is private. Write to a second file first, and then rename it (`os.replace`), so that a crash leaves no half file.
- **`unused() -> list[str]`**: the keys that nobody has asked for in this run, sorted. **`save(prune=True)`** removes them.

A missing file is an empty cassette.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
