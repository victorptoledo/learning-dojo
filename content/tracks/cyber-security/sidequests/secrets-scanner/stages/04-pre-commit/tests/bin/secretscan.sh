#!/bin/bash
# A stand-in for `python secretscan.py` (there is no Python on dojo-linux). It speaks the same
# command line as stage 3 for --stdin-name: lines with AKIA are findings (exit 1), a line
# FAILSCAN makes it fail (exit 2). Every call is recorded in $SECRETSCAN_LOG.
name=""
args=("$@")
for ((i = 0; i < ${#args[@]}; i++)); do
    if [ "${args[i]}" = "--stdin-name" ]; then
        name=${args[i + 1]}
    fi
done
printf 'call %s\n' "$*" >> "$SECRETSCAN_LOG"
content=$(cat)
printf 'content %s: %s\n' "$name" "$(printf '%s' "$content" | tr '\n' '|')" >> "$SECRETSCAN_LOG"
if grep -q FAILSCAN <<< "$content"; then
    echo "error: something broke" >&2
    exit 2
fi
found=$(grep -n AKIA <<< "$content" | cut -d: -f1)
if [ -z "$found" ]; then
    echo "0 secrets found" >&2
    exit 0
fi
while read -r line; do
    echo "$name:$line:aws-access-key-id:AKIA***"
done <<< "$found"
echo "$(wc -l <<< "$found") secrets found" >&2
exit 1
