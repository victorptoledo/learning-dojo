#!/usr/bin/env bash
# Usage: incoming.sh REPO
set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "usage: incoming.sh REPO" >&2
    exit 2
fi
repo=$1

git -C "$repo" fetch -q origin
read -r here there < <(git -C "$repo" rev-list --left-right --count main...origin/main)
git -C "$repo" log --reverse --format='+ %s' main..origin/main

if [ "$here" -gt 0 ] && [ "$there" -gt 0 ]; then
    echo "diverged: $here here, $there there"
    exit 1
elif [ "$there" -gt 0 ]; then
    if ! git -C "$repo" merge -q --ff-only origin/main > /dev/null 2>&1; then
        echo "incoming.sh: local changes are in the way" >&2
        exit 1
    fi
    echo "moved forward by $there"
elif [ "$here" -gt 0 ]; then
    echo "you have $here to push"
else
    echo "up to date"
fi
