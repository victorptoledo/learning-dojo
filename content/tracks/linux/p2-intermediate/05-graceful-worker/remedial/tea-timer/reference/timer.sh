#!/usr/bin/env bash
# Usage: timer.sh TICKS STATE - counts ticks and answers SIGUSR1, SIGTERM and SIGINT.
if [ "$#" -ne 2 ] || ! [[ $1 =~ ^[1-9][0-9]*$ ]]; then
    echo "usage: timer.sh TICKS STATE" >&2
    exit 2
fi
ticks=$1
state=$2
left=$ticks

trap 'rm -f "$state"' EXIT
trap 'echo "cancelled"; exit 130' TERM INT
trap 'echo "left: $left"' USR1
echo "$$" > "$state"

for ((n = 1; n <= ticks; n++)); do
    sleep "${TICK:-1}" &
    pid=$!
    wait "$pid"
    while kill -0 "$pid" 2> /dev/null; do
        wait "$pid"
    done
    left=$((ticks - n))
    echo "tick $n"
done
echo "tea is ready"
