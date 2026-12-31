#!/usr/bin/env bash
# A pre-receive hook: branch names, main and file sizes.
set -euo pipefail
problems=0

problem() {
    echo "rules: $1" >&2
    problems=$((problems + 1))
}

while read -r _ new ref; do
    if [[ $new =~ ^0+$ ]]; then
        if [ "$ref" = refs/heads/main ]; then
            problem "main cannot be deleted"
        fi
        continue
    fi

    if [[ $ref == refs/heads/* ]]; then
        name=${ref#refs/heads/}
        if ! [[ $name =~ ^(main|(feature|fix)/[a-z0-9-]+)$ ]]; then
            problem "bad branch name: $name"
        fi
    fi

    while read -r type size path; do
        if [ "$type" = blob ] && [ "$size" -gt 100000 ]; then
            problem "too big: $path"
        fi
    done < <(
        git rev-list --objects "$new" --not --all \
            | git cat-file --batch-check='%(objecttype) %(objectsize) %(rest)'
    )
done

[ "$problems" -eq 0 ]
