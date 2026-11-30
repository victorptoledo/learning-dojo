Retrieved documents are the part of a prompt that grows without limit. Add list variables
and a token budget.

## List variables

A declared name ending in `[]` (`variables: question, docs[]`) is a **list variable** named
`docs`. It is optional (no value is an empty list), its value must be a list of strings
(`variable 'docs' must be a list of strings` otherwise), and `{{docs}}` inserts the items
joined by a blank line (`"\n\n"`); with `| xml`, each item is escaped. Everything else stays
as it was.

## `count_tokens` and `Template.fit`

```python
def count_tokens(text: str) -> int          # ceil(len(text) / 4), the dojo's estimate
def fit(self, values: dict, budget: int) -> Fitted
```

`Fitted` is a dataclass with `messages` (as `render` returns them), `tokens` (the sum of
`count_tokens` over every message's content) and `dropped`, a dict from list variable to how
many of its items were left out (only the ones that lost some; `{}` when everything fit).

`fit` checks the values like `render`, then renders. While the prompt is over the budget, it
drops the **last** item of a list variable and renders again: the last declared list loses
items first, and only when it is empty does the one declared before it start losing. The
instructions, the question and the other variables are never cut. When even every list empty
does not fit, it raises `TemplateError(["needs N tokens, budget is M"])`, where `N` is the size
with every list empty. `fit` never changes the lists it was given.

> [!TIP]
> Retrieval returns documents best first, so dropping from the end keeps the most relevant
> ones. Copy each list before you pop from it.
