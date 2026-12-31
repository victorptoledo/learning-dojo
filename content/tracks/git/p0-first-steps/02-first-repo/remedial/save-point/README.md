# Save Point

Practice for *First Repository*. Write `save.sh REPO [MESSAGE]`. It commits **everything** that changed in the working
tree of `REPO`: new, edited and deleted files.

```text
$ bash save.sh notes "Add shopping list"
saved: Add shopping list
$ bash save.sh notes
nothing to save
```

1. Stage all changes. Files that `.gitignore` names stay out.
2. When nothing is staged, print `nothing to save` and exit `0` without a commit.
3. Otherwise commit with `MESSAGE`, or with `Save point` when it is missing, and print `saved: MESSAGE`. Print nothing
   else: `git commit -q` is quiet.

Errors go to **stderr**: no argument or more than two prints `usage: save.sh REPO [MESSAGE]`, exit `2`; a `REPO` that is
not a Git repository prints `save.sh: not a git repository: REPO`, exit `1`.

Commands: `git -C REPO add -A`, `git -C REPO diff --cached --quiet` (its status is 0 when nothing is staged),
`git -C REPO rev-parse --git-dir`, `${2:-Save point}`. The tests set an identity: do not run `git config`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
