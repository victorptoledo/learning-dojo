#!/usr/bin/env bash
# Usage: release.sh [-n] REPO
set -euo pipefail

dry_run=no
if [ "${1:-}" = "-n" ]; then
    dry_run=yes
    shift
fi
if [ "$#" -ne 1 ]; then
    echo "usage: release.sh [-n] REPO" >&2
    exit 2
fi
repo=$1

last=$(git -C "$repo" tag --merged HEAD --list 'v*' --sort=-v:refname \
    | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | head -n 1 || true)

if [ -z "$last" ]; then
    next=v0.1.0
else
    subjects=$(git -C "$repo" log --format=%s "$last..HEAD")
    if [ -z "$subjects" ]; then
        echo "release.sh: nothing to release" >&2
        exit 1
    fi
    IFS=. read -r major minor patch <<< "${last#v}"
    if grep -qE '^[a-z]+(\([^)]*\))?!: ' <<< "$subjects"; then
        next=v$((major + 1)).0.0
    elif grep -qE '^feat(\([^)]*\))?: ' <<< "$subjects"; then
        next=v$major.$((minor + 1)).0
    else
        next=v$major.$minor.$((patch + 1))
    fi
fi

if [ "$dry_run" = no ]; then
    git -C "$repo" tag -a -m "Release $next" "$next"
fi
echo "$next"
