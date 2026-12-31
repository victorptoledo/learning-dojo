#!/usr/bin/env bash
# Usage: exposed.sh SS_FILE SSHD_FILE
set -euo pipefail

if [ "$#" -ne 2 ] || [ ! -f "$1" ] || [ ! -r "$1" ] || [ ! -f "$2" ] || [ ! -r "$2" ]; then
    echo "usage: exposed.sh SS_FILE SSHD_FILE" >&2
    exit 2
fi
sockets=$1
sshd=$2

# The value sshd uses for a keyword (given in lower case): the first one, in lower case.
setting() {
    awk -v name="$1" 'tolower($1) == name { print tolower($2); exit }' "$sshd"
}

report=$(
    awk '$4 !~ /^127\./ && $4 !~ /^\[::1\]:/ { port = $4; sub(/.*:/, "", port); print port }' "$sockets" \
        | sort -nu \
        | awk '$1 != 22 && $1 != 443 { print "close port " $1 }'
    [ "$(setting passwordauthentication)" = no ] || echo "ssh allows passwords"
    [ "$(setting permitrootlogin)" = no ] || echo "ssh allows root"
)

if [ -z "$report" ]; then
    echo "nothing exposed"
    exit 0
fi
echo "$report"
exit 1
