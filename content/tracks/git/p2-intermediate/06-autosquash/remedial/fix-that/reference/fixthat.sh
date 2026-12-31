#!/usr/bin/env bash
# Usage: fixthat.sh REPO BASE FILE
set -euo pipefail

if [ "$#" -ne 3 ]; then
    echo "usage: fixthat.sh REPO BASE FILE" >&2
    exit 2
fi
repo=$1
base=$2
file=$3

if git -C "$repo" diff --quiet HEAD -- "$file"; then
    echo "fixthat.sh: no change in $file" >&2
    exit 1
fi

target=$(git -C "$repo" log -1 --format=%H "$base..HEAD" -- "$file")
if [ -z "$target" ]; then
    echo "fixthat.sh: no commit to fix for $file" >&2
    exit 1
fi
subject=$(git -C "$repo" log -1 --format=%s "$target")

git -C "$repo" add -- "$file"
git -C "$repo" commit -q --fixup="$target"
GIT_SEQUENCE_EDITOR=true git -C "$repo" rebase -q -i --autosquash "$target~1" > /dev/null 2>&1
echo "fixed: $subject"
