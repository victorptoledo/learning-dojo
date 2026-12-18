#!/usr/bin/env bash
# Usage: fork-sync.sh REPO [BRANCH]
# Brings a fork's main up to date with upstream and rebases BRANCH on it. See README.md.
set -euo pipefail

fail() {
    echo "fork-sync: $2" >&2
    exit "$1"
}

repo=${1:-}
branch=${2:-}
[ -n "$repo" ] || fail 1 "usage: fork-sync.sh REPO [BRANCH]"
git -C "$repo" rev-parse --git-dir > /dev/null 2>&1 || fail 1 "not a git repository: $repo"
cd "$repo"
git remote get-url upstream > /dev/null 2>&1 || fail 1 "no remote named upstream"
git remote get-url origin > /dev/null 2>&1 || fail 1 "no remote named origin"
[ -z "$(git status --porcelain)" ] || fail 1 "the working tree has uncommitted changes"
if [ -n "$branch" ]; then
    git rev-parse --verify -q "refs/heads/$branch" > /dev/null || fail 1 "no branch named $branch"
fi

start=$(git symbolic-ref --short -q HEAD || git rev-parse HEAD)

git fetch -q upstream
git fetch -q origin

# main may only move forward: commits on the fork's main that upstream lacks would be lost or pushed by accident.
if ! git merge-base --is-ancestor main upstream/main; then
    fail 2 "main has diverged from upstream/main"
fi
git branch -f main upstream/main 2> /dev/null || git merge -q --ff-only upstream/main
git push -q origin main

if [ -n "$branch" ]; then
    before=$(git rev-parse "$branch")
    if ! git rebase -q main "$branch" > /dev/null 2>&1; then
        git rebase --abort
        git checkout -q "$start"
        [ "$(git rev-parse "$branch")" = "$before" ] || git branch -f "$branch" "$before"
        fail 3 "conflict rebasing $branch on main"
    fi
    # Only overwrite the fork's branch if it is still what we last fetched.
    git push -q --force-with-lease="$branch" origin "$branch"
fi

git checkout -q "$start"
echo "synced main to $(git rev-parse --short main)${branch:+, rebased $branch}"
