#!/usr/bin/env bash
# Usage: touched.sh REPO PATH
if [ "$#" -ne 2 ]; then
    echo "usage: touched.sh REPO PATH" >&2
    exit 2
fi
repo=$1
path=$2

story=$(git -C "$repo" log --format='%as %an: %s' -- "$path")
if [ -z "$story" ]; then
    echo "touched.sh: no history: $path" >&2
    exit 1
fi

echo "$story"
echo "commits: $(echo "$story" | wc -l)"
echo "people: $(git -C "$repo" log --format=%ae -- "$path" | sort -u | wc -l)"
