# At the Same Time

Practice for *Prompt Chain*. A chain runs one step after the other. But often steps do not need each other: translate the title, sum up the text, find the tags. Then they can run **at the same time**. Write `graph.py` with `asyncio`.

A `Step` has a `name` and a `template`. In the template, `{{input}}` is the text that you begin with, and `{{tags}}` is the answer of the step `tags`. So the template says on what a step waits, and nobody writes it down twice.

**`waits_for(step) -> set[str]`**: the names in the template, without `input`. (Spaces inside of the braces are fine.)

**`check(steps) -> list[str]`** finds all problems before anything costs money, sorted: `a is there twice`, `b waits for x, which does not exist`, `a, b wait for each other` (all steps that can never start for this reason, also those that only wait for them, sorted; unknown names are treated as finished here), and `input is no name for a step`.

**`async run(steps, text, ask, at_once=5) -> dict[str, str]`** returns the answers of all steps, in the order of `steps`. `ask(prompt)` is an async function.

- With problems: `ValueError`, and `ask` is never called.
- A step starts **as soon as** all that it waits for is done, not in fixed rounds. But never more than `at_once` calls at the same time.
- Fill in all placeholders at once. An answer can have `{{input}}` in it, and that must stay as it is.
- When a step fails, cancel all others that are still running, wait until they have really ended, and raise the **original** exception, not a group.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
