Add `answer(small, large, system, user, samples=5, needed=3, max_cost=None) -> Answer(text, model,
cost)`, with `Answer` a frozen dataclass of those three fields.

1. `vote` with the `small` model and the settings given. Each small call costs 1.
2. When the vote has a winner: `Answer(winner, "small", cost)`.
3. Otherwise ask the `large` model once, with the same prompt; it costs 10. Its answer is read
   and normalised as in the vote, `None` when it has none: `Answer(text, "large", cost)`.
4. When `max_cost` is given and the large call would take the cost above it, do not call it:
   `Answer(None, "small", cost)`.

| Case | Result |
|---|---|
| the small model agrees in 3 calls | `Answer("4", "small", 3)` |
| it cannot agree after 4 calls; the large model answers | `Answer("lisbon", "large", 14)` |
| the same with `max_cost=13` | `Answer(None, "small", 4)` |

> [!TIP]
> Disagreement between samples is a cheap signal that a question is hard: that is when the
> expensive model is worth paying for.
