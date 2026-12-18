# Sidequest: Agent harness

An agent is a prompt plus a loop plus tools, and most of what makes it reliable and cheap
lives outside the prompt: what the model can open when it needs it, when the loop stops, how the
context is laid out so it can be cached, what goes to sub-agents, and what happens when it fails
in production. You build that harness in `harness.py`, offline, with fake models written in the
tests. Tool definitions, validation and `call_tool` are given in the starter (you wrote them in
the Intermediate phase). Five stages:

1. **Context just in time:** tools to list, search and read files, with results cut to a token
   budget and a way to go on.
2. **Loop:** the agent loop in the Messages API shape, stopping on an answer, a step limit, a
   token budget, or a call repeated in a loop.
3. **Caching:** a simulator of prefix caching that shows what a stable layout saves, and a
   detector of the values that break it.
4. **Sub-agents:** self-contained briefs, and delegation that returns summaries instead of whole
   transcripts.
5. **Failures:** failure modes read from call records, rates per prompt version, and fallbacks
   behind circuit breakers that always end in an answer.

How it is checked: pytest imports `harness` and calls what each stage README names; `ruff`
checks the style. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: show an AI your loop and ask which failure of a
real model (malformed tool input, a tool that hangs, a refusal mid-task) it would handle badly.
