#!/bin/sh
# Plays the station of /tmp/radio.conf.
trap 'echo "radio: off"; exit 0' TERM INT
station=$(sed -n 's/^station=//p' /tmp/radio.conf)
volume=$(sed -n 's/^volume=//p' /tmp/radio.conf)
echo "radio: pid $$ plays $station at $volume"
while true; do
    sleep 1 &
    wait $!
done
