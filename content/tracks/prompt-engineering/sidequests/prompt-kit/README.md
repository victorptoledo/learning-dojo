# Sidequest: Prompt kit

Prompts pasted into code as strings drift: a variable renamed in one place, a rule copied into
ten prompts and fixed in nine, a document that pushes the question out of the context window.
You build a small kit that keeps prompts in files, the way a team keeps code, in three stages:

1. **Template files** with a header (name, version, declared variables) and one section per
   message, where every mistake is found when the file loads, not when a request renders it.
2. **A library**: shared partials, an `xml` filter that keeps user text inside its tags, and
   many versions of a prompt side by side.
3. **A token budget**: list variables for retrieved documents, trimmed from the end until the
   prompt fits.

How it is checked:

- The entry point is `promptkit.py`: `load(path)`, `Template`, `TemplateError` and, later,
  `Library`, `count_tokens` and `Template.fit`. The contract tests write template files in a
  temporary folder and check what loads, what renders and every problem text.
- No model is called: what is tested is the code around the prompt, which is where most
  prompt bugs live.
- Use the standard library only. `tests/` is yours too: add your own pytest tests there.

When you are done, `[A]` copies a review prompt: ask an AI which template mistakes your
loader still lets through.
