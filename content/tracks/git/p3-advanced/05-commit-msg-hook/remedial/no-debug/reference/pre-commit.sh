#!/usr/bin/env bash
# A pre-commit hook: refuses staged lines with DO NOT COMMIT or debugger;
set -euo pipefail

found=$(
    git diff --cached -U0 --no-color --no-ext-diff --no-prefix | awk '
        /^diff --git / { header = 1; next }
        header && /^\+\+\+ / { path = substr($0, 5); next }
        /^@@ / {
            header = 0
            line = $3
            sub(/^\+/, "", line)
            sub(/,.*/, "", line)
            next
        }
        !header && /^\+/ {
            if (match($0, /DO NOT COMMIT|debugger;/))
                print path ":" line ": " substr($0, RSTART, RLENGTH)
            line++
        }
    '
)

if [ -n "$found" ]; then
    echo "$found" >&2
    echo "pre-commit: remove the lines above, or use --no-verify" >&2
    exit 1
fi
