# Where It Hesitated

Practice for *The Sampler*. Many APIs can return the probability of every token, as a logarithm: `logprob`. `0.0` is certain, `-0.7` is about one half, and `-4.6` is one percent. Nobody reads them, but they show you **where** a model was guessing. Write `hesitation.py`. A `Token` has a `text`, its `logprob` and `others`: a dictionary with the best other
tokens and their logprobs.

| Function | Returns |
| --- | --- |
| `probability(tokens) -> float` | the probability of the whole text: the product of all, so `exp` of the **sum**. `1.0` without tokens |
| `perplexity(tokens) -> float` | `exp` of the negative **average**. 1.0 is always certain, and 4.0 is as if the model had to choose between 4 equal tokens each time. `1.0` without tokens |
| `margin(token) -> float` | the probability of the token minus that of the best other one, `1.0` without others. It can be negative, when the sampler took the second best |
| `weak_spots(tokens, below=0.2) -> list[Spot]` | the places where the margin is smaller than `below` |

A `Spot` has `start` and `end` (places in the text, so that you can mark it), `text`, `margin` and `instead`: the best other token. Tokens with only spaces are never weak. Two weak tokens that stand **directly** side by side become one spot: `text` is both, `margin` is the smaller one, and `instead` belongs to this smaller one.

Before a program shows an amount of money or a name that a model has read from a letter, it can look here first. A person must check the weak spots, not everything. (But careful: a model can be very sure and wrong.)

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
