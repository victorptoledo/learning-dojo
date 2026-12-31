#!/usr/bin/env bash
# Usage: willmerge.sh REPO BRANCH
set -euo pipefail

if [ "$#" -ne 2 ]; then
    echo "usage: willmerge.sh REPO BRANCH" >&2
    exit 2
fi
repo=$1
branch=refs/heads/$2

if ! git -C "$repo" show-ref --verify -q "$branch"; then
    echo "willmerge.sh: no branch $2" >&2
    exit 2
fi

if git -C "$repo" merge-base --is-ancestor "$branch" HEAD; then
    echo "already merged"
    exit 0
fi

commits=$(git -C "$repo" rev-list --count "HEAD..$branch")
if git -C "$repo" merge-base --is-ancestor HEAD "$branch"; then
    echo "fast-forward: $commits commits"
    exit 0
fi

if result=$(git -C "$repo" merge-tree --write-tree --name-only --no-messages HEAD "$branch"); then
    echo "clean merge: $commits commits"
    exit 0
fi
echo "$result" | tail -n +2 | LC_ALL=C sort -u | sed 's/^/conflict: /'
exit 1
