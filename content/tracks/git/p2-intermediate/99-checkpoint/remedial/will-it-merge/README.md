# Will It Merge

Practice for *Checkpoint 2*. Write `willmerge.sh REPO BRANCH`. It says what merging `BRANCH` into the current branch would
do, and **changes nothing**: no file, no commit, no branch, also when there are uncommitted changes.

| Situation | Output | Exit |
| --- | --- | --- |
| `BRANCH` has nothing new | `already merged` | `0` |
| the current branch is an ancestor of `BRANCH` | `fast-forward: N commits` | `0` |
| a merge without conflicts | `clean merge: N commits` | `0` |
| a merge with conflicts | `conflict: PATH` for each file, by name | `1` |

`N` counts the commits of `BRANCH` that the current branch does not have.

An unknown branch: `willmerge.sh: no branch BRANCH` on stderr, exit `2`. Not exactly two arguments:
`usage: willmerge.sh REPO BRANCH` on stderr, exit `2`.

> [!TIP]
> `git merge-tree --write-tree --name-only --no-messages HEAD BRANCH` merges in memory. Its exit status is `0` for a clean
> merge and `1` with conflicts; the first line of its output is a tree and the next lines are the conflicted files.
> `git merge-base --is-ancestor A B` answers "does B contain A?" with its status.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
