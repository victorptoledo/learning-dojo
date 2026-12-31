#!/usr/bin/env bash
# Usage: lost.sh REPO [HASH]
set -euo pipefail

if [ "$#" -lt 1 ] || [ "$#" -gt 2 ]; then
    echo "usage: lost.sh REPO [HASH]" >&2
    exit 2
fi
repo=$1

if [ "$#" -eq 2 ]; then
    if ! commit=$(git -C "$repo" rev-parse -q --verify "$2^{commit}"); then
        echo "lost.sh: no commit $2" >&2
        exit 1
    fi
    branch=rescued-$(git -C "$repo" rev-parse --short "$commit")
    git -C "$repo" branch "$branch" "$commit"
    echo "rescued $(git -C "$repo" log -1 --format=%s "$commit") on $branch"
    exit 0
fi

found=no
while read -r commit; do
    if [ -z "$(git -C "$repo" for-each-ref --contains "$commit" refs/heads refs/tags)" ]; then
        git -C "$repo" log -1 --format='%h %s' "$commit"
        found=yes
    fi
done < <(git -C "$repo" log -g --format=%H HEAD | awk '!seen[$0]++')

if [ "$found" = no ]; then
    echo "nothing lost"
fi
