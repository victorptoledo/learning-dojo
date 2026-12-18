# The Sampler

A model does not write words: at every step it scores every token in its vocabulary (the
**logits**), and a sampler picks one. The settings you pass in an API call (`temperature`,
`top_k`, `top_p`, penalties, a seed) are the knobs of that sampler. Write it in
`sampling.py`, on a vocabulary of a few tokens, to see exactly what each knob does.

`ranked(probs)` is given: tokens from the most to the least likely, equal probabilities in
alphabetical order. Use it wherever order matters.

| Function | Returns |
| --- | --- |
| `apply_penalties(logits, generated, presence=0, frequency=0)` | A new dict: each logit minus `presence` if the token appears in `generated` at all, minus `frequency` times the number of times it appears. Tokens of `generated` that are not in `logits` are ignored. |
| `softmax(logits, temperature=1)` | Probabilities: `exp(logit / temperature)` for every token, divided by their sum. `ValueError` when the temperature is 0 or below. Subtract the largest scaled logit before `exp`, or `exp(1000)` overflows. |
| `greedy(logits)` | The token with the highest logit (ties: alphabetically first). |
| `top_k(probs, k)` | The `k` most likely tokens, renormalised so they add up to 1. `ValueError` when `k` < 1. |
| `top_p(probs, p)` | The **nucleus**: walking from the most likely token, keep tokens until their probabilities add up to at least `p`, then renormalise. At least one token is always kept. `ValueError` unless 0 < `p` ≤ 1. |
| `sample(probs, rng)` | Call `rng.random()` once, then walk the ranked tokens adding up their probabilities, and return the first token where the sum goes above the draw. |
| `next_token(logits, *, temperature=1, k=None, p=None, rng=None)` | Temperature 0: `greedy`, with no draw. Otherwise `softmax` at that temperature, then `top_k` if `k` is given, then `top_p` if `p` is given, then `sample` (with `random.Random()` if no `rng`). |

With `{"cat": 0.5, "dog": 0.25, "fish": 0.15, "eel": 0.1}`: `top_k(…, 2)` is
`{"cat": 2/3, "dog": 1/3}`, `top_p(…, 0.7)` is the same, and `sample` with a draw of `0.6`
returns `"dog"` (0.5 < 0.6 < 0.75).

Run the tests with `uv run pytest`. There are 38 tests: 2 in `tests/test_visible.py` and 36
hidden ones, plus ruff.
