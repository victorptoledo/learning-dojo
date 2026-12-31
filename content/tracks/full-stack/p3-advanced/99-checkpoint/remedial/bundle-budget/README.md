# The Bundle Budget

Practice for *Checkpoint 3*. Nobody makes a page slow on purpose. It grows by a few kilobytes each week. A **budget** in the pipeline stops this. The build tool writes down its files:

```ts
{
  "main.js": { bytes: 40000, imports: ["react.js"], lazy: ["chart.js"] },
  "react.js": { bytes: 140000, imports: [], lazy: [] },
  "chart.js": { bytes: 300000, imports: ["react.js"], lazy: [] },
}
```

`imports` must load before the page works. `lazy` loads later, when somebody needs it. Write in `budget.ts`:

- **`firstLoad(files, page): string[]`** returns all files that this page loads at the start: itself, its imports, their imports, and so on. Each one once, sorted by name. Files can import each other in a circle. A `lazy` file does not count, **except** when some file at the start also imports it normally.
- **`check(files, budgets): Result[]`** gets the budgets in bytes, such as `{ "main.js": 200000 }`. For each page, in the order of `budgets`: `{ page, bytes, budget, ok, largest }`. Exactly the budget is `ok`. `largest` has the names of the three largest files of the first load, the largest first, the same size by name.
- **`compare(before, after, page): string`** is one line for the pull request:

| Situation | Text |
| --- | --- |
| larger | `main.js: 180.0 kB → 480.0 kB (+300.0 kB, +167%), new: chart.js` |
| smaller | `main.js: 480.0 kB → 180.0 kB (-300.0 kB, -63%), gone: chart.js` |
| the same number of bytes | `main.js: 180.0 kB, no change` |

A kB is 1,000 bytes. The percent is the change without its sign, rounded with `Math.round`. `new:` and `gone:` list the files of the first load that came and went, with `, ` between them. Without any, that part is missing. When both are there: `…, new: a.js, b.js, gone: c.js`. When the page was not there before, `+100%` and everything is new.

A name that is not in the files throws an `Error` with `unknown file: NAME`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
