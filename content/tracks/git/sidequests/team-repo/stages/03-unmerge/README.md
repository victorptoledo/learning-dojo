The coupons branch was merged on Friday and broke checkout. Take it back without rewriting
`main` (others have pulled it), then land it again once it is fixed.

`team.sh unmerge REPO MERGE` reverts the merge commit `MERGE` on the current branch:
`git revert -m 1`, keeping the side the merge was made on (parent 1) and undoing what the merged
branch brought. Print `reverted <short id of MERGE>: <subject of the new commit>`. Refused with
exit 2: a detached `HEAD`, uncommitted changes, a commit that is not a merge, a merge that is not
on the current branch. A revert that conflicts with later changes is aborted: exit 1.

Then the trap. The branch gets a fix and someone merges it again: Git sees that the branch's old
commits are **already merged** (the revert did not remove them from history, it added a commit that
undoes them), so only the new fix comes in, on top of code that no longer exists.

`team.sh reland REPO BRANCH` does it right:

1. Find the revert commits on the current branch of merges that brought in commits of `BRANCH`
   (the merge's second parent is an ancestor of `BRANCH`), skipping reverts that were reverted
   already. A merge revert's message says `This reverts commit <id>, reversing ...`.
2. Revert each of them, newest first (**revert the revert**: Git calls the result
   `Reapply "..."`), printing `restored <short id of the revert>: <subject>`.
3. Merge `BRANCH` with `--no-ff`, printing `merged BRANCH: <subject>`; or
   `nothing more to merge from BRANCH` when it is already in.

Any conflict aborts and puts the branch back where it started: exit 1.
