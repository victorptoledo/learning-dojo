# Sidequest: Traced assistant

The support assistant works in the demo. Before it meets customers it needs what the
Advanced phase is about: it must not send personal data to a model provider, it must not
invent answers, it must not blow the budget, and when something goes wrong at 3 a.m. you
must be able to see what happened. You build it in `assistant.py`, over **scripted models**
(plain functions from prompt to reply), in four stages:

1. **Redact:** emails, card numbers and phone numbers become placeholders before the model
   sees them, and come back in the answer.
2. **Grounded:** the model must answer in JSON citing the retrieved chunks; one repair, then
   an honest refusal.
3. **Budget:** token costs, a budget per tenant that switches to a cheaper model near the
   limit and refuses past it, and a cache for repeated questions.
4. **Trace:** a trace per question with nested spans, durations from a clock you control,
   tokens and costs, errors, and latency percentiles and cost per tenant.

How it is checked: pytest imports `assistant` and calls the functions and classes each stage
README names, with fake models, retrievers and clocks; `ruff` checks the style. Run
`uv run pytest` locally.

When you are done, `[A]` copies a review prompt: ask an AI which PII your regexes miss, and
what an attacker could do with the citations check alone.
