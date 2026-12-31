#!/usr/bin/env bash
# Usage: status.sh REPO BRANCH
set -euo pipefail

if [ "$#" -ne 2 ]; then
    echo "usage: status.sh REPO BRANCH" >&2
    exit 2
fi
repo=$1
branch=refs/heads/$2
fork=refs/remotes/origin/$2
upstream=refs/remotes/upstream/main

has() { git -C "$repo" show-ref --verify -q "$1"; }
# count FROM TO: the commits that TO has and FROM does not.
count() { git -C "$repo" rev-list --count "$1..$2"; }

if ! has "$upstream"; then
    echo "status.sh: no upstream/main, add the remote and fetch" >&2
    exit 1
fi
if ! has "$branch"; then
    echo "status.sh: no branch $2" >&2
    exit 1
fi

work=$(count "$upstream" "$branch")
moved=$(count "$branch" "$upstream")
if has "$fork"; then
    unpushed=$(count "$fork" "$branch")
else
    unpushed=$work
fi

if [ "$work" -eq 0 ]; then
    next=delete
elif [ "$moved" -gt 0 ]; then
    next=rebase
elif [ "$unpushed" -gt 0 ]; then
    next=push
else
    next="open a pull request"
fi

echo "your work: $work commits"
echo "upstream moved: $moved commits"
echo "not pushed: $unpushed commits"
echo "next: $next"
