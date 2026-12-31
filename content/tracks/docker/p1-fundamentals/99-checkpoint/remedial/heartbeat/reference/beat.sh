#!/bin/sh
# Prints a word every $EVERY seconds and counts in $STATE/count. Stops at once on SIGTERM.
trap 'echo stopping; exit 0' TERM INT
echo "pid $$, every $EVERY s"
count=$(cat "$STATE/count" 2> /dev/null || echo 0)
while true; do
    count=$((count + 1))
    echo "$count" > "$STATE/count" || exit 1
    word=$(awk -v n="$count" '{ word[NR] = $0 } END { print word[(n - 1) % NR + 1] }' words.txt)
    echo "beat $count: $word"
    sleep "$EVERY" &
    wait $!
done
