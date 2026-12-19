`team.sh backport REPO RELEASE COMMIT...` cherry-picks fixes from `main` onto the release branch
`RELEASE`, in the order given, **all or nothing**:

- Each pick uses `-x`, so the release commit says `(cherry picked from commit ...)`.
- A commit already on the release is skipped: either it is an ancestor of `RELEASE`, or a commit
  with the **same patch** is there under another id (someone cherry-picked it before).
  `git cherry` compares patch ids.
- The work happens in a **worktree of its own**, detached at `RELEASE`, removed at the end: the
  user's checkout, index and untracked files never move. At the end, `RELEASE` moves to the new
  commit with `git update-ref`, giving the old value too, so a branch someone moved meanwhile is
  not overwritten.
- On a conflict, abort, remove the worktree, leave `RELEASE` where it was, and exit 1 with:

  ```text
  team: abc1234 Fix the README conflicts on release/1.0: README.md
  team: nothing was changed; backport it by hand
  ```

Output, one line per commit and a summary:

```text
pick 9f2c1e0 Document make
skip 3b7a9d2 Fix the README (already on release/1.0)
release/1.0: 1 picked, 1 skipped
```

Refused with exit 2: a `RELEASE` that is not a local branch or is checked out in any worktree,
an unknown commit, a merge commit (backport the commits it brought instead), a root commit.
