#!/usr/bin/env bash
# Usage: mirror.sh SRC DEST
set -euo pipefail
export LC_ALL=C

if [ "$#" -ne 2 ] || [ ! -d "$1" ]; then
    echo "usage: mirror.sh SRC DEST" >&2
    exit 2
fi
src=$1
dest=$2

mkdir -p "$dest"
exec 9> "$dest/.lock"
if ! flock -n 9; then
    echo "mirror.sh: already running" >&2
    exit 75
fi

temporary="$dest/.copy.$$"
trap 'rm -f "$temporary"' EXIT

copied=0 same=0 conflicts=0
for file in "$src"/*; do
    if [ ! -f "$file" ] || [ -L "$file" ]; then
        continue
    fi
    name=${file##*/}
    original=$(sha256sum < "$file")
    if [ -e "$dest/$name" ]; then
        if [ "$(sha256sum < "$dest/$name")" = "$original" ]; then
            same=$((same + 1))
        else
            echo "mirror.sh: conflict: $name" >&2
            conflicts=$((conflicts + 1))
        fi
        continue
    fi
    cp "$file" "$temporary"
    if [ "$(sha256sum < "$temporary")" != "$original" ]; then
        echo "mirror.sh: bad copy: $name" >&2
        exit 1
    fi
    mv "$temporary" "$dest/$name"
    echo "copied $name"
    copied=$((copied + 1))
done

echo "$copied copied, $same same, $conflicts conflicts"
[ "$conflicts" -eq 0 ]
