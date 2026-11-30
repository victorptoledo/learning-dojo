# Sidequest: Ticket classifier

The support team wants each incoming ticket routed by a model. The model is the easy part;
the work is everything around it, in three stages:

1. **A label you can trust:** a prompt that keeps the ticket in its tag, a parser that reads
   the label out of a chatty answer, one retry, a fallback to a person and a cache.
2. **Numbers instead of impressions:** a labelled dataset and an offline evaluation with
   accuracy, precision, recall, F1 and a confusion matrix.
3. **A gate:** a saved baseline and a command that fails CI when a prompt or model change
   makes the accuracy, or any single label, worse.

How it is checked:

- The entry point is `tickets.py`. A model is any function `model(prompt) -> str`, so the
  contract tests pass fakes that answer from a script, count their calls or raise: no API key
  and no network.
- The names, the problem texts, the report keys and the exit codes in each stage are the
  contract. Use the standard library only. `tests/` is yours too.

When you are done, `[A]` copies a review prompt: ask an AI how many labelled tickets the gate
needs before its numbers mean anything.
