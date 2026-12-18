# Sidequest: Agent harness

An agent is a prompt plus a loop plus tools, and most of what makes it reliable and cheap
lives outside the prompt: how tools are described and checked, when the loop stops, how the
context is laid out so it can be cached, what goes to sub-agents, and how you know a change
helped. You build that harness in `harness.py`, offline, with fake models written in the
tests. Five stages:

1. **Tools:** JSON-schema parameters, strict validation with paths, and tool results that tell
   the model what went wrong.
2. **Loop:** the agent loop in the Messages API shape, stopping on an answer, a step limit, a
   token budget, or a call repeated in a loop.
3. **Caching:** a simulator of prefix caching that shows what a stable layout saves, and a
   detector of the values that break it.
4. **Sub-agents:** self-contained briefs, and delegation that returns summaries instead of whole
   transcripts.
5. **Experiments:** confidence intervals, a two-proportion test and sample sizes, to decide
   whether a new prompt ships.

How it is checked: pytest imports `harness` and calls what each stage README names; `ruff`
checks the style. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: show an AI your loop and ask which failure of a
real model (malformed tool input, a tool that hangs, a refusal mid-task) it would handle badly.
