#!/usr/bin/env bash
# Usage: lock.sh [-n] DIR - takes the permissions of group and others away.
dry_run=no
if [ "${1:-}" = "-n" ]; then
    dry_run=yes
    shift
fi
if [ "$#" -ne 1 ] || [ ! -d "$1" ]; then
    echo "usage: lock.sh [-n] DIR" >&2
    exit 2
fi
dir=$1

open=$(find "$dir" -mindepth 1 \( -type f -o -type d \) -perm /077 -printf '%P\n' | LC_ALL=C sort)
if [ -z "$open" ]; then
    echo "all private"
    exit 0
fi

while IFS= read -r path; do
    if [ "$dry_run" = yes ]; then
        echo "open $path"
    else
        chmod go= "$dir/$path"
        echo "closed $path"
    fi
done <<< "$open"
