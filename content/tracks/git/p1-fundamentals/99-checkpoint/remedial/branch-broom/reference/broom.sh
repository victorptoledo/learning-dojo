#!/usr/bin/env bash
# Usage: broom.sh [-n] REPO
dry_run=no
if [ "${1:-}" = "-n" ]; then
    dry_run=yes
    shift
fi
if [ "$#" -ne 1 ]; then
    echo "usage: broom.sh [-n] REPO" >&2
    exit 2
fi
repo=$1

if ! git -C "$repo" show-ref --verify -q refs/heads/main; then
    echo "broom.sh: no branch main" >&2
    exit 1
fi

current=$(git -C "$repo" symbolic-ref -q --short HEAD)
found=no
while read -r branch; do
    if [ "$branch" = main ] || [ "$branch" = "$current" ]; then
        continue
    fi
    found=yes
    if [ "$dry_run" = yes ]; then
        echo "would delete $branch"
    else
        git -C "$repo" branch -q -D "$branch"
        echo "deleted $branch"
    fi
done < <(git -C "$repo" for-each-ref --format='%(refname:lstrip=2)' --merged=refs/heads/main refs/heads)

if [ "$found" = no ]; then
    echo "nothing to delete"
fi
