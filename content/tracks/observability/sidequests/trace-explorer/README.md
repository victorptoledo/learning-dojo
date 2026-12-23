# Sidequest: Trace explorer

The Collector's file exporter writes traces as OTLP JSON, one document per line. That is a good way to keep the evidence of an incident, or to
attach a trace to a bug report, but nobody can read it. You build the reader, in one module, `traces.py`, in four stages:

1. **Import:** OTLP JSON to spans and trees, with duplicates removed and orphans kept.
2. **Critical path:** which work, moment by moment, decided how long the request took.
3. **Map and search:** who calls whom, and which traces are worth opening.
4. **The program:** a waterfall in the terminal, and a page that you can send to somebody.

The format is the one of the OpenTelemetry protocol: look at the JSON encoding in its specification if a field surprises you. How it is
checked: pytest calls the functions that each stage README names, and in stage 4 runs the program. Use only the standard library. Run your
tests locally with `uv run pytest`.

When you are done, `[A]` copies a review prompt: ask an AI how your critical path would mislead you if the clocks of two machines differ by
50 milliseconds.
