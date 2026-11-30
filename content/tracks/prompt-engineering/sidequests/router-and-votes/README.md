# Sidequest: Router and votes

One prompt rarely does a whole job. The Intermediate phase splits work into steps: a router
that sends a request to the right prompt, sections of a long document read in parallel, several
samples that vote, and a larger model kept for the cases where the small one disagrees with
itself. You write those workflows in `flows.py`, in four stages:

1. **Router:** the routing prompt, the route read from a chatty reply, one corrective retry,
   then a fallback.
2. **Sections:** a document cut at paragraphs within a token budget, one note per section asked
   in parallel, and the useful notes combined.
3. **Votes:** self-consistency: sample, read the tagged answer, normalise, and stop as soon as
   one answer has enough votes or none can get them.
4. **Escalation:** vote with the small model, ask the large model only without agreement, and
   count the cost against a cap.

How it is checked:

- A model is a plain function `model(system, user) -> str`. The tests pass scripted fakes that
  record every call, so they check the exact prompts sent, how many calls were made, and in the
  sections stage that two calls were in flight at once. No real model is ever called.
- Untrusted text (requests, documents, notes) is escaped with `html.escape(text, quote=False)`
  before it goes inside a tag.
- Standard library only. `tests/` is yours too.

When you are done, `[A]` copies a review prompt: ask an AI which of these steps it would merge
into one prompt with a stronger model, and how to measure whether that is better.
