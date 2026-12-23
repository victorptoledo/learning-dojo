# Sidequest: The error budget office

Every quarter the same meeting: one team shows a green dashboard, another says that customers complained, and nobody agrees whether
the release may go out. An error budget ends that discussion only if everyone trusts the number, and the rules were written down **before** the
incident. You build the program that keeps the number and applies the rules, in one module, `slo.py`, in five stages:

1. **Specification:** objectives in a TOML file, and all its mistakes in one answer.
2. **Counts:** good and total events per minute in SQLite, for events and for time slices.
3. **Alerts:** burn rates over two windows, for any objective, and quiet when there is little traffic.
4. **Budget:** what is left, when it runs out, what was excluded and by whom, and a decision.
5. **The program:** a gate for the pipeline and a report for the review.

Time is a whole number everywhere: **minutes** since any starting point you like. Nothing reads the clock. How it is checked: pytest uses the
functions and classes that each stage README names, and in stage 5 runs the program. Use only the standard library. Run your tests locally
with `uv run pytest`.

When you are done, `[A]` copies a review prompt: ask an AI how a team could make your gate say `ship` without making the service better, and
which of those ways you would notice.
