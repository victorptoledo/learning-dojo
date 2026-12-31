#!/bin/sh
# Prints whether it has a password, then waits.
trap 'exit 0' TERM INT
if [ -s "$PASSWORD_FILE" ] || [ -n "$PASSWORD" ]; then
    echo "door: password loaded"
else
    echo "door: no password"
fi
echo "door: user $(id -u)"
while true; do
    sleep 1 &
    wait $!
done
