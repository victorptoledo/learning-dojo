# The Quiet Chart

Practice for *Render Budget*. `ReportPage.tsx` works, but typing a title feels slow: every key renders `SalesChart` again and
adds up all the sales again. `measure.ts` counts both; do not change it, and keep the two `count(...)` calls.

Keep the behaviour and meet this budget:

| When the user... | `chart` | `total` |
| --- | --- | --- |
| types in **Title** | 0 | 0 |
| ticks **Only 2026** | 1 | 1 |
| gets a new `sales` array from the parent | 1 | 1 |

There are two ways, and both are fine:

- `useMemo` for the filtered sales, and `memo` around `SalesChart`. `memo` compares props with `Object.is`, so it helps only if
  the array is the same object. `sales.filter(...)` makes a new one every time.
- Move the title and its state into a component of its own. Then a key renders only that component, and nothing needs to be
  remembered. Prefer this one when it fits.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
