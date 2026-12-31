# Lost Commits

Practice for *Reflog Rescue*. After a `git reset --hard` or a deleted branch, the commits are still there: only their
names are gone. Write `lost.sh REPO [HASH]`.

**Without `HASH`**, list the commits that `HEAD` visited and that **no** branch or tag reaches any more:

```text
$ bash lost.sh shop
a1b2c3d Add coupons
9e8f7a6 Try another layout
```

- One line for each commit, `SHORTHASH SUBJECT`, the most recently visited first, and each commit once.
- Only commits that stand in the reflog of `HEAD` themselves; their parents are not needed.
- Nothing lost: print `nothing lost`.

**With `HASH`**, create the branch `rescued-SHORTHASH` at that commit and print `rescued SUBJECT on rescued-SHORTHASH`. The
branch that is checked out does not change. A `HASH` that names no commit: `lost.sh: no commit HASH` on stderr, exit `1`.

No argument or more than two: `usage: lost.sh REPO [HASH]` on stderr, exit `2`.

> [!TIP]
> `git log -g --format=%H HEAD` walks through the reflog. `awk '!seen[$0]++'` keeps the first of equal lines.
> `git for-each-ref --contains HASH refs/heads refs/tags` prints nothing for a commit that nobody holds.
> `git rev-parse -q --verify "$hash^{commit}"` checks a name.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
