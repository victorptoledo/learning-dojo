#!/usr/bin/env bash
# Usage: save.sh REPO [MESSAGE]
if [ "$#" -lt 1 ] || [ "$#" -gt 2 ]; then
    echo "usage: save.sh REPO [MESSAGE]" >&2
    exit 2
fi
repo=$1
message=${2:-Save point}

if ! git -C "$repo" rev-parse --git-dir > /dev/null 2>&1; then
    echo "save.sh: not a git repository: $repo" >&2
    exit 1
fi

git -C "$repo" add -A
if git -C "$repo" diff --cached --quiet; then
    echo "nothing to save"
    exit 0
fi
git -C "$repo" commit -q -m "$message"
echo "saved: $message"
