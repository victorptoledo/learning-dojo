#!/bin/bash
# Git pre-commit hook: blocks a commit when a staged file holds a secret, as secretscan finds
# it. It scans the staged version (the index), not the file on disk, and fails closed: a
# scanner that breaks or is missing blocks the commit too.
set -u

blocked=0
found=0
while IFS= read -r -d '' path; do
    output=$(git show ":$path" | secretscan scan --stdin-name "$path")
    code=$?
    case $code in
        0) ;;
        1)
            printf '%s\n' "$output" >&2
            found=$((found + $(grep -c . <<< "$output")))
            ;;
        *)
            echo "pre-commit: secretscan failed on $path (exit $code)" >&2
            blocked=1
            ;;
    esac
done < <(git diff --cached --name-only --diff-filter=ACMR -z)

if [ "$found" -gt 0 ]; then
    echo "pre-commit: commit blocked: $found secret(s) in staged files." >&2
    echo "Remove them, or mark a line holding a known fake with 'secretscan: allow'." >&2
    blocked=1
fi
exit "$blocked"
