#!/bin/sh
# Heats the oven, then bakes until it is told to stop.
trap 'rm -f /tmp/hot; echo closed; exit 0' TERM INT
echo "heating as $(id -u)"
sleep 2
touch /tmp/hot
echo "the oven is hot"
while true; do
    sleep 1 &
    wait $!
done
