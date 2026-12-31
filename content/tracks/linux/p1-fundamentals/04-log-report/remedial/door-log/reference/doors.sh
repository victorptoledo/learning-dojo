#!/usr/bin/env bash
# Usage: doors.sh FILE
if [ "$#" -ne 1 ]; then
    echo "usage: doors.sh FILE" >&2
    exit 2
fi
file=$1
if [ ! -f "$file" ] || [ ! -r "$file" ]; then
    echo "doors.sh: cannot read $file" >&2
    exit 1
fi

people=$(cut -d' ' -f2 "$file" | sort -u | wc -l)
first=$(cut -d' ' -f1 "$file" | sort | head -n 1)
read -r count door < <(cut -d' ' -f3 "$file" | sort | uniq -c | sort -k1,1nr -k2,2)

echo "people: $people"
echo "first: $first"
echo "busiest: $door $count"
