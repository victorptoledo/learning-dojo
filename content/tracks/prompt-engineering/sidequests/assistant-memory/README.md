# Sidequest: Long-term memory for an assistant

A support assistant talks to the same customer for months. Its context window cannot hold
every past conversation, and should not: the more it holds, the worse the model reads it. So
the assistant keeps **notes** outside the window (the plan the customer is on, the language
they prefer, the refund still open) and puts only the few that matter into each new prompt.

Build that memory in `memory.py`, in four stages: notes with versions and expiry, recall that
fits a token budget, a metaprompt that writes notes from a conversation, and probes that
measure whether the memory still answers the questions that matter.

- `pytest` runs your tests and the dojo's; `ruff check` and `ruff format --check` are
  checked too. Everything is offline: the "model" in the tests is a scripted function.
- Standard library only. Tokens are estimated as `ceil(len(text) / 4)`, which is close enough
  for budgeting English text.

When you are done, `[A]` copies a review prompt: ask an AI about your design.
