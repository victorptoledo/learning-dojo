#!/usr/bin/env bash
# Usage: hours.sh [-p PROJECT] FILE
usage() {
    echo "usage: hours.sh [-p PROJECT] FILE" >&2
    exit 2
}

project=
while getopts ':p:' option; do
    case $option in
        p) project=$OPTARG ;;
        *) usage ;;
    esac
done
shift $((OPTIND - 1))
[ "$#" -eq 1 ] || usage

awk -F';' -v project="$project" '
    /^#/ || /^[[:space:]]*$/ { next }
    $3 !~ /^[0-9]+$/ {
        print "hours.sh: line " NR ": bad minutes" > "/dev/stderr"
        next
    }
    project != "" && $2 != project { next }
    { minutes[$1] += $3; total += $3 }
    END {
        sorted = "LC_ALL=C sort"
        for (name in minutes) printf "%s %.2f\n", name, minutes[name] / 60 | sorted
        close(sorted)
        printf "total %.2f\n", total / 60
    }
' "$1"
