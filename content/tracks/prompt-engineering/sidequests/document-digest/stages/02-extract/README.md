Ask each chunk for facts and check what comes back.

```python
EXTRACT_INSTRUCTIONS = (
    "List the facts in the document above that help answer the question. "
    'Reply with JSON only: {"facts": [{"claim": "...", "quote": "..."}]}, '
    "where quote is copied word for word from the document. "
    'If nothing helps, reply {"facts": []}.'
)
```

| Name | Does |
| --- | --- |
| `extraction_prompt(chunk, question)` | `<document index="I" start="S">`, newline, the chunk text, newline, `</document>`, a blank line, `<question>`, newline, the question, newline, `</question>`, a blank line, `EXTRACT_INSTRUCTIONS` |
| `parse_json_reply(reply)` | the first JSON **object** found: first in ```` ``` ```` or ```` ```json ```` fences, then in every top-level `{...}` of the text (braces inside JSON strings, escaped quotes included, do not count); `ValueError` when none parses |
| `validate_facts(obj, chunk)` | `(kept, rejected)` |

**Validating.** `obj["facts"]` must be a list (else `ValueError`). A fact is kept when it is a
dict whose `claim` and `quote` are non-empty strings and whose quote, with all whitespace runs
squashed to one space, is inside the chunk's text squashed the same way. Kept facts are
`{"claim", "quote"}` stripped, plus `"chunk"`: the chunk's index. Rejected ones are
`(position, "shape")` or `(position, "quote not found")`.

> [!NOTE]
> Models invent quotes. Checking them against the source is the cheapest hallucination filter
> there is.
