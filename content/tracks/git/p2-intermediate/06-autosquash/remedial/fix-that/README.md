# Fix That

Practice for *Tidy a Branch*. You forgot a line in a file that you committed three commits ago. Write
`fixthat.sh REPO BASE FILE`. On the branch that is checked out, it puts the change of `FILE` into the commit it belongs to:

1. Find the **newest** commit of `BASE..HEAD` that changed `FILE`: the target.
2. Stage `FILE` and record it as a fixup of the target.
3. Fold it in at once, without opening an editor, and print `fixed: SUBJECT`, with the subject of the target.

```text
$ bash fixthat.sh shop main cart.sh
fixed: Add cart
```

Afterwards the branch has as many commits as before, with the same subjects in the same order, and `FILE` holds your
change. Commits on `BASE` are never rewritten.

Errors on stderr, exit `1`, with nothing changed:

| Situation | Message |
| --- | --- |
| `FILE` has no uncommitted change | `fixthat.sh: no change in FILE` |
| no commit of `BASE..HEAD` changed `FILE` | `fixthat.sh: no commit to fix for FILE` |

Not exactly three arguments: `usage: fixthat.sh REPO BASE FILE`, exit `2`. The tests change no other file, and the fold
never conflicts.

> [!TIP]
> `git log -1 --format=%H BASE..HEAD -- FILE` finds the target. `git commit -q --fixup=HASH` writes the special subject.
> `GIT_SEQUENCE_EDITOR=true git rebase -q -i --autosquash HASH~1` accepts the list as it is; the target is on top of
> `BASE`, so it always has a parent.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
