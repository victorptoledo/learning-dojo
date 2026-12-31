#!/usr/bin/env bash
# Usage: rattle.sh LOG [MIN]
log=${1:-}
min=${2:-5}

if [ ! -f "$log" ] || [ ! -r "$log" ]; then
    echo "rattle.sh: cannot read '$log'" >&2
    exit 2
fi
if ! [[ $min =~ ^[0-9]+$ ]] || [ "$((10#$min))" -lt 1 ]; then
    echo "rattle.sh: MIN must be a number above 0" >&2
    exit 2
fi

# With " between the fields, $2 is the request and $3 begins with the status.
report=$(LC_ALL=C awk -F'"' -v min="$((10#$min))" '
    {
        split($1, before, " ")
        address = before[1]
        split($3, after, " ")
        status = after[1]
        if (split($2, request, " ") < 2) next
        path = request[2]
        sub(/\?.*/, "", path)
    }
    status == "404" {
        all[address]++
        if (!seen[address, path]++) paths[address]++
    }
    status == "200" && (path ~ /^\/admin/ || index(path, "/.")) && !(address in found) {
        found[address] = path ~ /^[A-Za-z0-9\/._-]+$/ ? path : "(strange path)"
    }
    END {
        for (address in paths)
            if (paths[address] >= min)
                print address, paths[address], all[address] (address in found ? " FOUND " found[address] : "")
    }
' "$log" | LC_ALL=C sort -k2,2nr -k1,1)

[ -n "$report" ] || exit 0
printf '%s\n' "$report"
exit 1
