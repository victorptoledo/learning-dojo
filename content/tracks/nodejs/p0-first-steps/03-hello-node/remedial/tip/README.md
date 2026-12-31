# The Tip Calculator

Practice for *Hello, Node*. A program with one job:

```text
$ node bin.ts 40
tip 4.00, total 44.00
$ node bin.ts --percent 15 42.50
tip 6.38, total 48.88
$ node bin.ts soup
error: not an amount: soup
```

Write two functions in `tip.ts`. `bin.ts` is done.

| Function | Does |
| --- | --- |
| `tip(amount, percent)` | `{ tip, total }`, both rounded to cents: `Math.round(value * 100) / 100` |
| `main(argv, io)` | Runs the program and returns the exit code |

`main` uses `parseArgs` from `node:util` with one option, `--percent` (short `-p`, type `string`, default `"10"`), and
`allowPositionals: true`. There is exactly one positional argument, the amount.

| Situation | Output | Exit code |
| --- | --- | --- |
| all fine | `tip T, total S` on stdout, with two decimals (`toFixed(2)`) | `0` |
| the amount is not a number above 0 | `error: not an amount: <text>` on stderr | `2` |
| the percent is not a number from 0 to 100 | `error: not a percent: <text>` on stderr | `2` |
| no amount, more than one, or an unknown option | `usage: tip [--percent N] <amount>` on stderr | `2` |

`parseArgs` throws when it meets an unknown option. Remember that `Number("")` is `0` and `Number("soup")` is `NaN`.

Run the tests with `npm test` after `npm install`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
