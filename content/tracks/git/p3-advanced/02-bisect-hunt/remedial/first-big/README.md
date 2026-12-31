# First Big Commit

Practice for *Regression Hunt*. A page got slow because `bundle.js` grew. Write two scripts.

## `check.sh LIMIT`

The test that `git bisect run` calls at the root of a checkout. Its exit status answers:

- `125` ("cannot say, skip this one") when `bundle.js` does not exist or is empty: the build was broken there;
- `0` (good) when `bundle.js` has at most `LIMIT` bytes;
- `1` (bad) when it is bigger.

It prints nothing.

## `firstbig.sh REPO GOOD LIMIT`

Finds the first commit after `GOOD` with a `bundle.js` that is too big, up to `HEAD`, and prints it as
`HASH SUBJECT` (short hash). Nothing else goes to stdout.

```text
$ bash firstbig.sh shop v1.0 5000
3f9a2c1 Add a date library
```

At `GOOD` the file is fine and at `HEAD` it is too big; the tests make sure of that. Afterwards the branch that was
checked out is checked out again. Not exactly three arguments: `usage: firstbig.sh REPO GOOD LIMIT` on stderr, exit `2`.

> [!TIP]
> `check.sh` is not in the history, so call it with its full path: `$(cd "$(dirname "$0")" && pwd)/check.sh`.
> `git bisect start -q BAD GOOD`, `git bisect run bash CHECK LIMIT`, then read `refs/bisect/bad` **before**
> `git bisect reset -q`. `wc -c < file` counts bytes.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
