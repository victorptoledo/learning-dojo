Fill in `tickets.py`. A model is any function `model(prompt: str) -> str`: the tests pass
fakes that answer from a script, count their calls or raise, so no API key is needed.

| Function | Does |
|---|---|
| `prompt_for(ticket) -> str` | The prompt: it names the four labels, asks for the label only, and puts the stripped ticket inside `<ticket>` and `</ticket>`, with `html.escape(..., quote=False)` so a ticket cannot close the tag |
| `parse_label(answer) -> str \| None` | The label in a model's answer, or `None` |
| `Classifier(model)` | Keeps the model, a `calls` counter (model calls made) and a cache |
| `Classifier.classify(ticket) -> str` | One of `LABELS`, or `FALLBACK` (`"needs_human"`) |

## `parse_label`

Models do not answer `bug`; they answer `Bug.`, `**bug**`, `` `bug` ``, `"bug"`,
`Label: bug` or `bug\nBecause the app crashes...`. Take the **first line**, strip spaces,
`*`, backticks and quotes around it and a final `.`, drop a leading `label:` (any case) the
same way, and compare without case. Anything that is not then exactly a label (`bugs`,
`a bug`, `billing or bug`, an empty answer) is `None`.

## `classify`

1. A blank ticket raises `ValueError`.
2. Tickets are the same when they are equal after collapsing whitespace and `casefold()`:
   the same ticket is answered from the cache, with no model call.
3. Ask the model with `prompt_for(ticket)`. If the answer has no label, ask **once** more with
   the same prompt followed by a blank line and a note that says the answer was not one of the
   labels and lists them. Still no label: `FALLBACK`. A person will look at it.
4. If the model raises, the result is `FALLBACK` and it is **not** cached, so a later call
   tries again. Every other result, `FALLBACK` included, is cached.

`calls` counts every call made to the model, retries included.

> [!TIP]
> `str.strip("*`\"' ")` removes any mix of those characters from both ends.
