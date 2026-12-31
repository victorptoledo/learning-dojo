# Constant Folding

Practice for *Checkpoint 2*. You write `day * (60 * 60 * 24) + 0`, and a good compiler turns it into `day * 86400`. This step is called an **optimization pass**: it takes a tree and gives a smaller tree with the same meaning. `Expr` is done. Write `Optimizer.simplify(Expr)`.

An expression is a `Num`, a `Var` or a `Bin` with an operator (`+`, `-`, `*`, `/`) and two sides. The numbers are `long`, and `/` divides like Java does.

| Rule | Before | After |
| --- | --- | --- |
| two numbers | `2 * 3` | `6` |
| nothing to add | `x + 0`, `0 + x`, `x - 0` | `x` |
| nothing to multiply | `x * 1`, `1 * x`, `x / 1` | `x` |
| the same variable | `x - x` | `0` |
| two numbers in a chain | `(x + 2) + 3`, `(x * 2) * 3` | `x + 5`, `x * 6` |

- Work from the leaves up. A result can make another rule possible: `x * (3 - 2)` is `x`.
- **Do not change what the program does.** `1 / 0` throws when the program runs, so it must stay in the tree, and the compiler must not crash either. For the same reason `x * 0` becomes `0` only when `x` **cannot fail**: a side with a `/` in it can, unless that `/` divides by a number that is not 0. The same is true for
  `0 * x`. (`x - x` is only for two equal `Var`s.)
- `simplify` of a result changes nothing more. A variable is only a name: `x` stays `x`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
