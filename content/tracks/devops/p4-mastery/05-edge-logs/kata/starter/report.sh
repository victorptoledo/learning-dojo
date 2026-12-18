#!/usr/bin/env bash
# Usage: report.sh [FILE]
# Summarises the JSON lines written by parse.sh. See README.md.
set -euo pipefail

if [ $# -gt 0 ]; then
    exec < "$1"
fi

jq -s -r '"requests \(length)"'
