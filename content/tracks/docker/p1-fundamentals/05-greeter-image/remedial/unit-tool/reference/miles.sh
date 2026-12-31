#!/bin/sh
# Usage: miles.sh KM... - turns kilometres into miles, with DIGITS decimals.
for km in "$@"; do
    awk -v km="$km" -v digits="$DIGITS" 'BEGIN { printf "%s km = %." digits "f mi\n", km, km * 0.621371 }'
done
