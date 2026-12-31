#!/usr/bin/env bash
# Usage: switch.sh NEW CURRENT | --undo CURRENT
set -euo pipefail

if [ "$#" -ne 2 ]; then
    echo "usage: switch.sh NEW CURRENT | --undo CURRENT" >&2
    exit 2
fi
new=$1
current=$2

if [ "$new" = "--undo" ]; then
    if [ ! -e "$current.old" ]; then
        echo "switch.sh: nothing to undo" >&2
        exit 1
    fi
    mv "$current.old" "$current"
    echo "restored"
    exit 0
fi

bad=$(awk '!/^[[:space:]]*$/ && !/^#/ && !/^[a-z][a-z0-9_]*=/ { print NR; exit }' "$new")
if [ -n "$bad" ]; then
    echo "switch.sh: $new:$bad: bad line" >&2
    exit 1
fi

if cmp -s "$new" "$current"; then
    echo "unchanged"
    exit 0
fi

temporary=$(mktemp "$current.XXXXXX")
trap 'rm -f "$temporary"' EXIT
cat "$new" > "$temporary"
if [ -e "$current" ]; then
    cp -p "$current" "$current.old"
fi
mv "$temporary" "$current"
echo "switched"
