# Can You Trust the Judge?

Practice for *Eval Harness*. "Is this answer friendly?" No rule can check that, so teams ask another model: an **LLM judge**. It is cheap, it never sleeps, and maybe it is wrong. So let people grade 100 answers too, and compare. Write `judge.py`.

**`agreement(human, judge) -> Agreement`** gets two lists of `True` (good) and `False`. `Agreement` has:

- `rate`: the part of the cases with the same grade;
- `kappa`: Cohen's kappa, `(rate - chance) / (1 - chance)`. When 95 of 100 answers are good, a judge who always says "good" has a rate of 0.95, and it is useless: its kappa is 0. `chance` is the rate that two people would have by luck: both say good, plus both say bad, `h * j + (1 - h) * (1 - j)`, where `h` and `j` are the parts of `True`. When `chance` is 1, kappa is `1.0`;
- `too_kind` and `too_strict`: the places (from 0) where only the judge said good, and where only the human did. **Read these first**: each one is a missing sentence in the prompt of your judge.

Lists of different lengths, or empty ones: `ValueError`.

**`compare(judge, question, a, b) -> str`** asks which of two answers is better. `judge(question, first, second)` returns `"first"`, `"second"` or `"tie"`. Judges like the answer that they read first. So ask **twice**, the second time with the answers in the other order. When both times the same answer wins, return `"a"` or `"b"`, otherwise `"tie"`.

**`position_bias(judge, pairs) -> float`**: for a list of `(question, answer)`, ask the judge to compare each answer with **itself**. An honest judge says `"tie"`. Return the part of `"first"` minus the part of `"second"`: from -1 to 1, and 0 without pairs.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
