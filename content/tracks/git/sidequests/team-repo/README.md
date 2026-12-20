# Sidequest: The team's repository

Five people share one repository. The chores around it (will this branch merge? can this fix
go to the 1.0 release? how do we take back a merge that broke production, and how do we bring
it back later? is everyone on the same version of the vendored library?) are where teams lose
work. Write `team.sh`, one command per chore, each done **without touching anyone's checkout**
unless it is meant to:

```text
team.sh preview  REPO SOURCE TARGET       # what a merge would do, changing nothing
team.sh backport REPO RELEASE COMMIT...   # fixes onto a release branch, all or nothing
team.sh unmerge  REPO MERGE               # revert a merge on the current branch
team.sh reland   REPO BRANCH              # land a reverted branch again
team.sh bump     REPO PATH REF            # move a submodule to a published commit
team.sh subcheck REPO                     # submodules out of step
```

- Errors go to stderr as `team: message`. Exit code `2` for wrong use (bad arguments, unknown
  revisions, a state the command refuses), `1` for "it would conflict" or "something is out of
  step", `0` otherwise.
- The tests build repositories (and bare "remotes") in a temporary folder with Git 2.47, run
  `bash team.sh`, and compare the output, the refs, the index and the working tree. `shellcheck`
  is checked too.

When you are done, `[A]` copies a review prompt: ask an AI about your design.
