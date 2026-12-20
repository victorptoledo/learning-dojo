#!/usr/bin/env bash
# backup.sh: nightly backups that are atomic, verifiable, pruned and never overlap.
# See README.md for the rules. This first draft works, but it is not safe yet.
set -euo pipefail

src='' dest='' name=backup keep=7
while getopts ':s:d:n:k:' opt; do
    case $opt in
        s) src=$OPTARG ;;
        d) dest=$OPTARG ;;
        n) name=$OPTARG ;;
        k) keep=$OPTARG ;;
        *) exit 2 ;;
    esac
done

# todo: usage errors (exit 2), a missing SRC (exit 1), the lock (exit 75)
mkdir -p "$dest"

stamp=${BACKUP_TIME:-$(date -u +%Y%m%dT%H%M%SZ)}
archive="$dest/$name-$stamp.tar.gz"

# todo: absolute paths in the archive, not atomic, no checksum
tar -czf "$archive" "$src" 2> /dev/null

# todo: keep only the newest $keep archives of $name, with their checksums
# todo: the verify subcommand

echo "backup: created $archive (pruned 0)"
