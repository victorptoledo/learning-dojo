# Fork Status

Practice for *Fork Sync*. You work on a fork: `origin` is your copy and `upstream` is the project. Write
`status.sh REPO BRANCH`. It answers three questions about a branch from what was fetched last, and it changes and fetches
nothing:

```text
$ bash status.sh shop fix-typo
your work: 2 commits
upstream moved: 3 commits
not pushed: 1 commits
next: rebase
```

| Line | Meaning |
| --- | --- |
| `your work` | commits on `BRANCH` that `upstream/main` does not have |
| `upstream moved` | commits on `upstream/main` that `BRANCH` does not have |
| `not pushed` | commits on `BRANCH` that `origin/BRANCH` does not have; when `origin/BRANCH` does not exist, the same number as `your work` |
| `next` | the first that applies, below |

- `delete`: no work of your own (it was merged, or never started);
- `rebase`: upstream moved;
- `push`: something is not pushed;
- `open a pull request`: otherwise.

A missing `upstream/main`: `status.sh: no upstream/main, add the remote and fetch` on stderr, exit `1`. A `BRANCH` that is
not a local branch: `status.sh: no branch BRANCH` on stderr, exit `1`. Not exactly two arguments:
`usage: status.sh REPO BRANCH`, exit `2`.

Commands: `git rev-list --count A..B`, `git show-ref --verify -q refs/remotes/origin/BRANCH`. A function
`count FROM TO` saves you from writing the same line three times.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
