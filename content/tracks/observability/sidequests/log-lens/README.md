# Sidequest: A lens for logs

The log server is down, or the logs never got there: you have a folder with `app.log`, `app.log.1.gz` and a
terminal. `grep` finds text, but you want "errors of the checkout with status 500 or more, per version". You build
the tool for that, in one module, `loglens.py`, in three stages:

1. **Query language:** terms such as `level>=warn http.status>=500 -route=/health`, compiled into a function.
2. **Counting:** groups with their mean, 95th percentile and maximum, and a timeline in which silence is visible.
3. **The program:** files, compressed files and pipes, lines that are not JSON, readable output and exit codes.

The logs have one JSON object per line, with `ts`, `level` and `msg` as in the structured logging lesson, and any other
fields. How it is checked: pytest calls the functions that each stage README names, and in stage 3 runs the program. Use
only the standard library. Run your tests locally with `uv run pytest`.

When you are done, `[A]` copies a review prompt: ask an AI what your tool would do with a file of 20 GB, and which part
would fail first.
