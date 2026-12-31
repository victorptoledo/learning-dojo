#!/usr/bin/env bash
# Usage: limits.sh DIR...
set -euo pipefail

usage() {
    echo "usage: limits.sh DIR..." >&2
    exit 2
}

[ "$#" -gt 0 ] || usage
for dir in "$@"; do
    [ -d "$dir" ] || usage
done

# The number of a line "KEY NUMBER" of a file, or 0 when the file or the line is missing.
value() {
    local file=$1 key=$2 number=
    if [ -r "$file" ]; then
        number=$(awk -v key="$key" '$1 == key { print $2; exit }' "$file")
    fi
    echo "${number:-0}"
}

check() {
    local dir=$1 name kills current max periods percent
    name=$(basename "$dir")

    kills=$(value "$dir/memory.events" oom_kill)
    if [ "$kills" -gt 0 ]; then
        echo "$name: killed $kills times for memory"
        return 1
    fi

    if [ -r "$dir/memory.current" ] && [ -r "$dir/memory.max" ]; then
        current=$(< "$dir/memory.current")
        max=$(< "$dir/memory.max")
        if [ "$max" != max ] && [ "$max" -gt 0 ]; then
            percent=$((current * 100 / max))
            if [ "$percent" -ge 90 ]; then
                echo "$name: memory at $percent% of its limit"
                return 1
            fi
        fi
    fi

    periods=$(value "$dir/cpu.stat" nr_periods)
    if [ "$periods" -gt 0 ]; then
        percent=$(($(value "$dir/cpu.stat" nr_throttled) * 100 / periods))
        if [ "$percent" -ge 25 ]; then
            echo "$name: throttled in $percent% of its periods"
            return 1
        fi
    fi

    echo "$name: ok"
}

status=0
for dir in "$@"; do
    check "$dir" || status=1
done
exit "$status"
