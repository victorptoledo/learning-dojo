# Incoming

Practice for *Sync a Feature Branch*. Write `incoming.sh REPO`. `REPO` is a clone with `main` checked out, which follows
`origin/main`. The script brings in the server's work when that is safe:

1. Fetch `origin`.
2. Print each commit that the server has and `main` does not, oldest first, as `+ SUBJECT`.
3. Then print one last line:

| Situation | Last line | Exit |
| --- | --- | --- |
| the same commits on both sides | `up to date` | `0` |
| only the server has new ones: **fast-forward** `main` | `moved forward by N` | `0` |
| only you have new ones | `you have N to push` | `0` |
| both have new ones: change nothing | `diverged: N here, M there` | `1` |

Your uncommitted changes must survive. When a fast-forward would overwrite one, Git refuses: print
`incoming.sh: local changes are in the way` on stderr, exit `1`, and leave `main` where it was.

Not exactly one argument: `usage: incoming.sh REPO` on stderr, exit `2`.

> [!TIP]
> After the fetch, `git rev-list --left-right --count main...origin/main` prints both numbers.
> `git log --reverse --format='+ %s' main..origin/main` lists the new ones. `git merge -q --ff-only origin/main` moves
> only when it can, and never creates a merge commit.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
