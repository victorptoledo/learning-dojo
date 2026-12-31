#!/usr/bin/env bash
# Usage: df -Pi | inodes.sh [-w LIMIT]
set -euo pipefail

usage() {
    echo "usage: df -Pi | inodes.sh [-w LIMIT]" >&2
    exit 2
}

limit=80
while getopts ':w:' option; do
    case $option in
        w) limit=$OPTARG ;;
        *) usage ;;
    esac
done
shift $((OPTIND - 1))
[ "$#" -eq 0 ] || usage
[[ $limit =~ ^[1-9][0-9]?$|^100$ ]] || usage

report=$(
    awk -v limit="$limit" '
        NR == 1 || $1 == "tmpfs" || $1 == "devtmpfs" || $2 == 0 { next }
        $5 + 0 >= limit {
            mount = $6
            for (i = 7; i <= NF; i++) mount = mount " " $i
            printf "%d\t%s\t%s\n", $5, mount, $4
        }
    ' | LC_ALL=C sort -t$'\t' -k1,1nr -k2,2 | awk -F'\t' '{ printf "%s %d%% (%s free)\n", $2, $1, $3 }'
)

if [ -z "$report" ]; then
    echo "inodes ok"
    exit 0
fi
echo "$report"
exit 1
