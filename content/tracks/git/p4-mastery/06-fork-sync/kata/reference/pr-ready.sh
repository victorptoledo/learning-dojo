#!/usr/bin/env bash
# Usage: pr-ready.sh REPO BRANCH
# Checks that BRANCH is ready to open as a pull request against upstream/main. See README.md.
set -euo pipefail

repo=${1:-}
branch=${2:-}
if [ -z "$repo" ] || [ -z "$branch" ]; then
    echo "usage: pr-ready.sh REPO BRANCH" >&2
    exit 2
fi
git -C "$repo" rev-parse --verify -q "refs/heads/$branch" > /dev/null || { echo "no branch named $branch" >&2; exit 2; }
git -C "$repo" rev-parse --verify -q upstream/main > /dev/null || { echo "no upstream/main" >&2; exit 2; }

problems=()
base=upstream/main

if ! git -C "$repo" merge-base --is-ancestor "$base" "$branch"; then
    problems+=("not rebased on upstream/main")
fi
count=$(git -C "$repo" rev-list --count "$base..$branch")
if [ "$count" -eq 0 ]; then
    problems+=("no commits")
fi
while read -r hash; do
    [ -n "$hash" ] && problems+=("merge commit $(git -C "$repo" rev-parse --short "$hash")")
done < <(git -C "$repo" rev-list --merges "$base..$branch")
while IFS=' ' read -r hash subject; do
    [ -n "$hash" ] || continue
    short=$(git -C "$repo" rev-parse --short "$hash")
    case "$subject" in
        "fixup! "* | "squash! "* | "amend! "*) problems+=("unsquashed fixup $short") ;;
    esac
    if [ "${#subject}" -gt 72 ]; then
        problems+=("subject too long $short")
    fi
done < <(git -C "$repo" log --reverse --format='%H %s' "$base..$branch")
while IFS= read -r path; do
    [ -n "$path" ] || continue
    size=$(git -C "$repo" cat-file -s "$branch:$path")
    if [ "$size" -gt 1048576 ]; then
        problems+=("file too large $path")
    fi
done < <(git -C "$repo" diff --name-only --diff-filter=AM "$base...$branch")

if [ "${#problems[@]}" -gt 0 ]; then
    printf '%s\n' "${problems[@]}"
    exit 1
fi
echo "ready: $count commits"
