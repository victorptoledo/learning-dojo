# shellcheck shell=bash
# shellcheck disable=SC2154 # repo comes from helpers.sh
# Helpers of the disaster recovery tests: a backup store with a catalog and restore records.

backups="$BATS_TEST_TMPDIR/backups"
mkdir -p "$backups/files"
echo '[]' > "$backups/catalog.json"
PLATFORM_NOW=$(date -u -d 2026-03-10T12:00:00Z +%s)
export PLATFORM_NOW

# dump FILE [SQL]: a backup archive holding dump.sql (empty SQL: no dump.sql at all).
dump() {
    local work
    work=$(mktemp -d)
    if [ $# -lt 2 ] || [ -n "$2" ]; then
        printf '%s\n' "${2:-CREATE TABLE orders (id bigint);}" > "$work/dump.sql"
    else
        touch "$work/README"
    fi
    tar -czf "$backups/files/$1" -C "$work" .
    rm -rf "$work"
}

# backup SERVICE FILE TAKEN_AT REGION[:immutable]...: catalog entries for FILE, one per copy.
# The archive is made if it does not exist yet.
backup() {
    local service=$1 file=$2 at=$3 copy region immutable sum
    shift 3
    [ -f "$backups/files/$file" ] || dump "$file"
    sum=$(sha256sum "$backups/files/$file" | cut -d' ' -f1)
    for copy in "$@"; do
        region=${copy%%:*}
        immutable=false
        [ "$copy" = "$region:immutable" ] && immutable=true
        jq --arg s "$service" --arg f "$file" --arg at "$at" --arg r "$region" --argjson i "$immutable" --arg sum "$sum" \
            '. + [{service: $s, file: $f, taken_at: $at, region: $r, immutable: $i, sha256: $sum}]' \
            "$backups/catalog.json" > "$backups/catalog.new"
        mv "$backups/catalog.new" "$backups/catalog.json"
    done
}

# restored SERVICE TESTED_AT OK SECONDS: a restore test on record.
restored() {
    [ -f "$backups/restores.json" ] || echo '[]' > "$backups/restores.json"
    jq --arg s "$1" --arg at "$2" --argjson ok "$3" --argjson sec "$4" \
        '. + [{service: $s, file: "earlier.tar.gz", tested_at: $at, ok: $ok, seconds: $sec}]' \
        "$backups/restores.json" > "$backups/restores.new"
    mv "$backups/restores.new" "$backups/restores.json"
}
