# Check the Sums

Practice for *Answer Extractor*. When a model thinks step by step, it writes its calculations down. That is good for you: a program can calculate them again. One wrong line means that you should not trust the answer. Write `sums.py`.

**`find_sums(text) -> list[Sum]`** finds every calculation `A = B` in the text, as `Sum(text, claimed, correct)`:

- the left side has at least **two** numbers with `+`, `-`, `*`, `/`, `×`, `÷`, `−` (a long minus) or `x` between them, and maybe brackets. The right side is one number. Spaces do not matter, but a calculation is in **one line**;
- a number can have thousands commas and a decimal point, `1,250.50`, a minus in front, and a `$` or `€` in front that you ignore. On the right side there can be `about`, `≈` instead of `=`, or a unit behind it: only the number counts;
- `text` is the calculation as it stands there, from the first character to the last digit of the result;
- `correct` is the right result as a `Fraction`, or `None` when it cannot be calculated (a division by zero, or brackets that do not fit).

A chain is two calculations: `12 + 3 = 15 * 2 = 30` is `12 + 3 = 15` and `15 * 2 = 30`.

**`is_right(sum) -> bool`**: rounding is allowed, as far as the claimed number shows it. `10 / 3 = 3.33` is right, `3.34` is wrong, and `3` is right too. So the claimed number has *n* digits after the point: the difference must be at most half of its last place. `None` is never right.

**`first_mistake(text) -> Sum | None`** returns the first one that is wrong. Send this line back to the model, and it repairs its own reasoning much better than after "are you sure?".

No `eval`: this text comes from a model, and maybe from somebody behind it.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
