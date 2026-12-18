Use a model to grade answers, and measure how far to trust it.

```python
JUDGE_INSTRUCTIONS = "Score the answer on each criterion from 1 (poor) to 5 (excellent). Reply with one line per criterion, as name: score."
PAIRWISE_INSTRUCTIONS = "Which answer is better for the question? Reply with 1 or 2 only."
```

| Name | Does |
| --- | --- |
| `judge_prompt(question, answer, rubric)` | question and answer in tags, each followed by a blank line, then `<criteria>` with one `- name: description` line per criterion, `</criteria>`, a blank line and `JUDGE_INSTRUCTIONS` |
| `parse_scores(reply, rubric)` | `{criterion: score}` in rubric order; lines may start with `-` or `*`, use `**bold**`, any case, and end with `/5`; only scores 1 to 5 count; missing criteria are a `ValueError` "missing scores: a, b" |
| `cohen_kappa(a, b)` | agreement of two label lists beyond chance, 3 decimals: `(po − pe) / (1 − pe)` with `po` the share of equal labels and `pe` the sum over labels of the product of each list's share; 1.0 when `pe` is 1; empty or different lengths are a `ValueError` |
| `pairwise_prompt(question, first, second)` | the question, `<answer_1>` and `<answer_2>` in tags with blank lines between, then `PAIRWISE_INSTRUCTIONS` |
| `pairwise(judge, question, a, b)` | `(winner, consistent)`, see below |
| `position_bias(results)` | the share of `pairwise` results that were not consistent, 2 decimals (0.0 for none) |

**Pairwise.** `judge(prompt)` returns the model's reply. Ask with `a` first, then with `b`
first; a reply other than `1` or `2` (after stripping) is a `ValueError`. If both point to the
same answer, it wins (`"A"` or `"B"`) and the result is consistent; otherwise it is `("tie",
False)`: the judge preferred a position, not an answer.
