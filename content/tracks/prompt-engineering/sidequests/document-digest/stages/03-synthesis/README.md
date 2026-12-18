Merge the facts of all chunks and answer with citations.

```python
SYNTH_INSTRUCTIONS = (
    "Answer the question using only the numbered facts. "
    "End every sentence with the numbers of the facts it uses, like [2] or [1][3]. "
    "If the facts do not answer the question, say so."
)
```

| Name | Does |
| --- | --- |
| `claim_key(claim)` | case-folded, punctuation (anything not a word character or whitespace) removed, whitespace squashed |
| `merge_facts(fact_lists)` | one entry per claim key, in order of first appearance: `{"claim", "quote"}` of the first, and `"chunks"`, every chunk it was seen in, in order, without repeats |
| `synthesis_prompt(question, facts)` | `<facts>`, one line per fact `[N] claim (chunks 0, 1)` from 1, `</facts>`, a blank line, the question in `<question>` tags as before, a blank line, `SYNTH_INSTRUCTIONS` |
| `check_citations(answer, n_facts)` | `{"cited", "invalid", "uncited", "coverage"}` |

**Citations.** Split the answer into sentences after `.`, `!` or `?` followed by whitespace.
Each `[N]` in a sentence cites fact N: `cited` and `invalid` (outside 1 to `n_facts`) are
sorted distinct numbers; `uncited` lists the sentences without any `[N]`; `coverage` is the
share of facts cited, 2 decimals (0.0 with no facts).
