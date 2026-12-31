#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "usage: audit.sh BACKUPS" >&2
    exit 2
fi

services=0
problems=0
problem() {
    echo "$1"
    problems=$((problems + 1))
}

while read -r name tier minutes days || [ -n "$name" ]; do
    case "$name" in '' | '#'*) continue ;; esac
    services=$((services + 1))
    case "$tier" in
        critical) max_minutes=15 max_days=30 ;;
        standard) max_minutes=1440 max_days=90 ;;
        *)
            problem "$name: unknown tier '$tier'"
            continue
            ;;
    esac
    if [ "$minutes" -gt "$max_minutes" ]; then
        problem "$name: backup is $minutes minutes old, limit $max_minutes"
    fi
    if [ "$days" = never ]; then
        problem "$name: never tested a restore"
    elif [ "$days" -gt "$max_days" ]; then
        problem "$name: restore test is $days days old, limit $max_days"
    fi
done < "$1"

echo "audit: $services services, $problems problems"
[ "$problems" -eq 0 ]
