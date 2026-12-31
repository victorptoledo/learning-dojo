#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 3 ]; then
    echo "usage: set-option.sh FILE KEY VALUE" >&2
    exit 2
fi
file=$1 key=$2 value=$3

lines=()
found=0
changed=0
if [ -f "$file" ]; then
    while IFS= read -r line || [ -n "$line" ]; do
        if [[ $line == "$key="* ]]; then
            found=$((found + 1))
            if [ "$found" -gt 1 ]; then
                changed=1
                continue
            fi
            [ "$line" = "$key=$value" ] || changed=1
            line="$key=$value"
        fi
        lines+=("$line")
    done < "$file"
fi
if [ "$found" -eq 0 ]; then
    lines+=("$key=$value")
    changed=1
fi

if [ "$changed" -eq 1 ]; then
    printf '%s\n' "${lines[@]}" > "$file"
    echo "changed: $key"
else
    echo "ok: $key"
fi
