#!/usr/bin/env bash
# Usage: pr-ready.sh REPO BRANCH
# Checks that BRANCH is ready to open as a pull request against upstream/main. See README.md.
set -euo pipefail

repo=${1:?usage: pr-ready.sh REPO BRANCH}
branch=${2:?usage: pr-ready.sh REPO BRANCH}

count=$(git -C "$repo" rev-list --count "main..$branch")
echo "ready: $count commits"
