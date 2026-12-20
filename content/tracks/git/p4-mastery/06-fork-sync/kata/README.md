# Fork Sync

You contribute to a project you cannot push to: you **forked** it on GitHub, cloned your fork
(`origin`) and added the original as `upstream`. Two scripts make the routine safe. The tests use
local bare repositories in place of GitHub, so everything runs offline; the Git commands are the
same.

## 1. `fork-sync.sh REPO [BRANCH]`

1. Exit **1** with a message on stderr when `REPO` is not a Git repository, has no `upstream` or
   `origin` remote, has uncommitted changes, or `BRANCH` does not exist.
2. Fetch `upstream` and `origin`.
3. Your `main` may only **fast-forward** to `upstream/main`. If it has commits upstream does not
   have, exit **2** and push nothing. Otherwise move `main` to `upstream/main` and push it to
   `origin`.
4. With a `BRANCH`: **rebase** it on the new `main` (never merge `main` into it). On a conflict,
   abort the rebase, leave the branch exactly as it was and exit **3**. Otherwise push it to
   `origin` with `--force-with-lease`, never a plain `--force`: a rebased branch needs a forced
   push, and the lease refuses it if someone else pushed to it since you last fetched.
5. Leave the repository on the branch that was checked out when it started, with a clean tree.

## 2. `pr-ready.sh REPO BRANCH`

Checks the branch against `upstream/main` as it was last fetched (it does not fetch) and prints
one line per problem, in any order, then exits **1**:

| Problem | Line |
| --- | --- |
| `upstream/main` is not an ancestor of the branch | `not rebased on upstream/main` |
| no commits beyond `upstream/main` | `no commits` |
| a merge commit on the branch | `merge commit <short hash>` |
| a commit whose subject starts with `fixup! `, `squash! ` or `amend! ` | `unsquashed fixup <short hash>` |
| a subject longer than 72 characters | `subject too long <short hash>` |
| a file added or changed by the branch that is larger than 1 MiB | `file too large <path>` |

With no problems it prints `ready: N commits` and exits **0**. Wrong arguments exit **2**.

There is 1 test in `tests/visible.bats` and 11 hidden ones; shellcheck checks both scripts.
