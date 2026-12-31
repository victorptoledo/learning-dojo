#!/bin/sh
# Counts letters in /data/count and logs to standard output.
trap 'echo "worker: bye"; exit 0' TERM INT
echo "worker: pid $$"
echo "worker: user $(id -un)"
count=0
echo "$count" > /data/count || { echo "worker: cannot write /data/count" >&2; exit 1; }
echo "worker: ready"
while true; do
    count=$((count + 1))
    echo "$count" > /data/count
    echo "worker: $count letters"
    sleep 5 &
    wait $!
done
