#!/usr/bin/env bash
# Usage: firstbig.sh REPO GOOD LIMIT
set -euo pipefail

if [ "$#" -ne 3 ]; then
    echo "usage: firstbig.sh REPO GOOD LIMIT" >&2
    exit 2
fi
repo=$1
good=$2
limit=$3
check=$(cd "$(dirname "$0")" && pwd)/check.sh

git -C "$repo" bisect start HEAD "$good" > /dev/null 2>&1
git -C "$repo" bisect run bash "$check" "$limit" > /dev/null 2>&1
git -C "$repo" log -1 --format='%h %s' refs/bisect/bad
git -C "$repo" bisect reset > /dev/null 2>&1
