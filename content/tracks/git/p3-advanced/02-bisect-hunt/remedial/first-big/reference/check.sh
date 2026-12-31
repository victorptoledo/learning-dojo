#!/usr/bin/env bash
# Usage: check.sh LIMIT - exit 0 good, 1 too big, 125 cannot say.
if [ ! -s bundle.js ]; then
    exit 125
fi
[ "$(wc -c < bundle.js)" -le "$1" ]
