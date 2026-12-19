# Sidequest: Assistant in production

The demo worked. Now the bill grows with every user, the page must answer in three seconds, the
model writes SQL that someone will run, and nobody notices when answers get worse. In the Advanced
phase you built guardrails, a resilient gateway and traces. Here you build the rest of what keeps
an assistant cheap, fast and safe, in one module, `assistant.py`, in four stages:

1. **Router:** a small model first, the large one for long or hard requests, and escalation when
   the small answer fails a check, with the savings measured.
2. **Latency budget:** independent steps in parallel, optional steps dropped when time runs out,
   streaming with time to first token, and a cap on concurrent calls.
3. **Untrusted output:** SQL a model wrote is checked against an allowlist, limited, and run
   read-only with a deadline, and its results escaped for HTML.
4. **Alerts:** metrics per route from call records, and alerts on errors, latency, feedback and a
   tenant's cost.

Models are plain functions the tests script, so nothing calls a real API. How it is checked:
pytest calls the functions each stage README names. Run locally with `uv run pytest`.

When you are done, `[A]` copies a review prompt: ask an AI which of these four you would build
first for an assistant you know, and which numbers you would want on its dashboard on day one.
