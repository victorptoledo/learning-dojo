#!/usr/bin/env bash
# Usage: tidy.sh DIR - reports the files of a folder and links the newest one.
if [ "$#" -ne 1 ] || [ ! -d "$1" ]; then
    echo "usage: tidy.sh DIR" >&2
    exit 2
fi
dir=$1

files=$(find "$dir" -maxdepth 1 -type f -printf '.\n' | wc -l)
echo "files: $files"
if [ "$files" -eq 0 ]; then
    exit 0
fi

echo "empty: $(find "$dir" -maxdepth 1 -type f -empty -printf '.\n' | wc -l)"

newest=$(find "$dir" -maxdepth 1 -type f -printf '%T@ %f\n' | sort -n | tail -n 1 | cut -d' ' -f2-)
echo "newest: $newest"

echo "by first letter:"
find "$dir" -maxdepth 1 -type f -printf '%f\n' \
    | cut -c1 \
    | tr '[:upper:]' '[:lower:]' \
    | sort \
    | uniq -c \
    | sort -k1,1nr -k2,2 \
    | sed 's/^ *//'

ln -sfn "$newest" "$dir/latest"
