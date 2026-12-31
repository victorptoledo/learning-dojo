# Lucky or Better?

Practice for *Eval Harness*. A coin that shows heads 6 times out of 10 is no magic coin. So maybe version B was only lucky, too. You do not need much statistics to find out. Look only at the cases where the two versions are **different**. If both were equally good, each of these would be a coin toss. Write `luck.py`.

**`compare(a, b) -> Comparison`** gets two dictionaries from the case id to `True` or `False`. Other ids in one than in the other: `ValueError`. `Comparison` has:

- `better` and `worse`: the ids that only B solved, and those that only A solved, sorted;
- `chance`: how probable a result **at least so unequal** is with a fair coin (*exact sign test*, two sides). With `n` different cases and `k` as the smaller one of the two numbers: `2 * (C(n, 0) + C(n, 1) + … + C(n, k)) / 2ⁿ`, but at most 1. With no different case it is 1;
- `verdict`: `better` or `worse` when `chance` is at most 0.05, otherwise `cannot say`.

**`needed(better, worse, limit=0.05) -> int`**: "with 7 better and 2 worse we cannot say anything. How many more cases do we need?" Suppose it goes on in the same way: with `m` times the data, there are `m * better` and `m * worse`. Return the smallest whole `m` from 1 on for which `chance` is at most `limit`. When both numbers are the same, it never ends: `ValueError`.

**`flaky(runs) -> dict[str, float]`**: before you compare two versions, run the **same** one a few times. `runs` is a list of such dictionaries with the same ids. Return all cases that did not always have the same result, with the part of `True`, sorted by how near they are to one half, and then by id. A case that is a coin toss itself tells you nothing about your prompt.

Python can calculate with whole numbers of any size: calculate the sum as a whole number, and divide only at the end.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
