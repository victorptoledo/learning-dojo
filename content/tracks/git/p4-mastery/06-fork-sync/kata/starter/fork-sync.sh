#!/usr/bin/env bash
# Usage: fork-sync.sh REPO [BRANCH]
# Brings a fork's main up to date with upstream and rebases BRANCH on it. See README.md.
set -euo pipefail

repo=${1:?usage: fork-sync.sh REPO [BRANCH]}
branch=${2:-}

cd "$repo"
git pull upstream main
git push origin main
if [ -n "$branch" ]; then
    git checkout "$branch"
    git merge main
    git push -f origin "$branch"
fi
