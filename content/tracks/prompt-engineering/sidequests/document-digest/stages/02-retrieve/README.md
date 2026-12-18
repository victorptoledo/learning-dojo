Asking every chunk costs one call each, and a long prompt is read worst in the middle. Pick
the chunks worth asking, put them in a good order, then ask each for facts.

**Ranking with BM25.** `terms(text)` gives the words (`\w+`) in lower case (`casefold`),
without the `STOPWORDS`:

```python
STOPWORDS = frozenset(
    "a an and are as at be by do for how i in is it my of on or per the to what when with".split()
)
```

`rank_chunks(parts, question, k1=1.5, b=0.75)` scores every chunk against the question's
distinct terms. Here N is the number of chunks, df the number of chunks with the term, tf its
count in this chunk, `len` the chunk's number of terms and `avg` the average over all chunks:

```text
score = Σ ln((N - df + 0.5) / (df + 0.5) + 1) × tf × (k1 + 1) / (tf + k1 × (1 - b + b × len / avg))
```

It returns `(index, score)` pairs, scores rounded to 4 decimals, best first, then by index. No
chunks give `[]`.

**Order for attention.** `attention_order(items)` takes items best first and puts the best at
the start and the second best at the end: the 1st, 3rd, 5th... then ...6th, 4th, 2nd. The
weakest end up in the middle.

**`select_chunks(parts, question, top=3)`** is the best `top` chunks with a score above 0, in
attention order.

**Extraction.** Then ask each selected chunk:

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
dict whose `claim` and `quote` are non-empty strings. Kept facts are `{"claim", "quote"}`
stripped, plus `"chunk"`: the chunk's index. Rejected ones are `(position, "shape")`.

> [!NOTE]
> BM25 is what search engines used before embeddings, and it is still hard to beat on exact
> terms: names, numbers, clause titles. Many retrieval systems run it next to embeddings.
