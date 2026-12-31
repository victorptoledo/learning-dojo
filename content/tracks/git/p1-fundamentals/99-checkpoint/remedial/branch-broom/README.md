# Branch Broom

Practice for *Checkpoint 1*. Write `broom.sh [-n] REPO`. It deletes the local branches whose commits are all in `main`
already:

```text
$ bash broom.sh -n shop
would delete docs
would delete fix/vat
$ bash broom.sh shop
deleted docs
deleted fix/vat
```

- Print the branches by name, one on each line. With `-n` nothing is deleted.
- Never delete `main` or the branch that is **checked out**, even when it is merged.
- A branch with a commit that `main` does not have stays, and is not mentioned.
- When there is nothing to delete, print `nothing to delete`.
- `REPO` without a local branch `main`: `broom.sh: no branch main` on stderr, exit `1`. Not exactly one `REPO` after the
  optional `-n`: `usage: broom.sh [-n] REPO` on stderr, exit `2`.

"Merged" is a question about the graph: is the tip of the branch an **ancestor** of `main`?

> [!TIP]
> `git for-each-ref --format='%(refname:lstrip=2)' --merged=main refs/heads` lists them by name, without the `*` and the
> spaces of `git branch`. `git branch -d` compares with `HEAD` and not with `main`, so it can refuse: once you have
> checked the graph yourself, `git branch -q -D` is safe.
> `git symbolic-ref -q --short HEAD` names the current branch, and prints nothing in detached HEAD.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
