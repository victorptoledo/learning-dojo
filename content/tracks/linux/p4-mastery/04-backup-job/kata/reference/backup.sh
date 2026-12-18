#!/usr/bin/env bash
# backup.sh: nightly backups that are atomic, verifiable, pruned and never overlap.
set -euo pipefail

usage() {
    echo 'usage: backup.sh -s SRC -d DEST [-n NAME] [-k KEEP] | backup.sh verify ARCHIVE' >&2
    exit 2
}

verify() {
    local archive=$1 dir base
    dir=$(dirname -- "$archive")
    base=$(basename -- "$archive")
    if [[ ! -f $archive.sha256 ]] || ! (cd -- "$dir" && sha256sum --status -c -- "$base.sha256" 2> /dev/null); then
        echo "backup: checksum mismatch: $archive" >&2
        return 1
    fi
    if ! tar -tzf "$archive" > /dev/null 2>&1; then
        echo "backup: unreadable archive: $archive" >&2
        return 1
    fi
}

if [[ ${1:-} == verify ]]; then
    [[ $# -eq 2 ]] || usage
    verify "$2"
    echo "backup: ok $2"
    exit 0
fi

src='' dest='' name=backup keep=7
while getopts ':s:d:n:k:' opt; do
    case $opt in
        s) src=$OPTARG ;;
        d) dest=$OPTARG ;;
        n) name=$OPTARG ;;
        k) keep=$OPTARG ;;
        *) usage ;;
    esac
done
[[ -n $src && -n $dest ]] || usage
if [[ ! $keep =~ ^[0-9]+$ ]] || (( keep < 1 )); then
    usage
fi

if [[ ! -d $src ]]; then
    echo "backup: no such directory: $src" >&2
    exit 1
fi
mkdir -p -- "$dest"

exec 9> "$dest/.$name.lock"
if ! flock -n 9; then
    echo 'backup: already running' >&2
    exit 75
fi

stamp=${BACKUP_TIME:-$(date -u +%Y%m%dT%H%M%SZ)}
file="$name-$stamp.tar.gz"
archive="$dest/$file"
if [[ -e $archive ]]; then
    echo "backup: archive already exists: $archive" >&2
    exit 1
fi

tmp=$(mktemp -d -- "$dest/.$name.XXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
tar -C "$src" -czf "$tmp/$file" .
(cd -- "$tmp" && sha256sum -- "$file" > "$file.sha256")
verify "$tmp/$file"
mv -- "$tmp/$file.sha256" "$archive.sha256"
mv -- "$tmp/$file" "$archive"

mapfile -t archives < <(compgen -G "$dest/$name-*.tar.gz" | sort)
pruned=0
while (( ${#archives[@]} > keep )); do
    rm -f -- "${archives[0]}" "${archives[0]}.sha256"
    archives=("${archives[@]:1}")
    pruned=$(( pruned + 1 ))
done

echo "backup: created $archive (pruned $pruned)"
