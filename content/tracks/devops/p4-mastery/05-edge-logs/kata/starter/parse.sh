#!/usr/bin/env bash
# Usage: parse.sh [FILE]
# Turns reverse-proxy access log lines into one JSON object per line. See README.md.
set -euo pipefail

if [ $# -gt 0 ]; then
    exec < "$1"
fi

# A first try: only the address and the status. jq -R reads raw lines.
jq -R -c 'capture("^(?<addr>[^ ]+) .*\" (?<status>[0-9]{3}) ") | {client: .addr, status: (.status | tonumber)}'
