# Rest Days

Practice for *DP Toolkit*. A musician gets offers for the next days, with a different pay each day. After a concert the voice needs a day of rest, so nobody can work on **two days in a row**. Write `RestDays`.

- **`long most(int[] pay)`**: the most money that is possible. No offer is negative.
- **`List<Integer> days(int[] pay)`**: the days to work (from `0`, in order) for that money. When working and resting on a day give the same money, **rest**. So a day without pay is never in the list.

```text
pay  [3, 2, 5, 10, 7]   most → 15   days → [0, 2, 4]
pay  [8, 9, 1]          most → 9    days → [1]
```

Taking the best day first is wrong: in the first example it takes 10, loses 5 and 7, and ends with 13.

Find the state yourself: let `best[i]` be the most money of the **first `i` days**. For the next day there are only two choices, rest or work. Write both as a formula with smaller states. `most` only needs the last two values.

`days` needs the table. Start at the last day and go back: when `best[i]` is the same as `best[i - 1]`, that day was a rest.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
