#!/usr/bin/env bash
# Usage: report.sh [FILE]
# Summarises the JSON lines written by parse.sh. See README.md.
set -euo pipefail

if [ $# -gt 0 ]; then
    [ -r "$1" ] || { echo "report: cannot read $1" >&2; exit 1; }
    exec < "$1"
fi

jq -s -r '
def p95: sort | .[((length * 95 + 99) / 100 | floor) - 1];
. as $all
| "requests \(length)",
  ([$all[] | select(.cache != null)] as $cached
   | if ($cached | length) == 0 then "cache_hit_rate n/a"
     else "cache_hit_rate \(([$cached[] | select(.cache == "HIT")] | length) * 100 / ($cached | length) | round)%" end),
  ([$all[] | select(.upstream != null)] | group_by(.upstream)[]
   | "upstream \(.[0].upstream) requests \(length) errors \([.[] | select(.status >= 500)] | length) p95_ms \([.[] | .upstream_ms | select(. != null)] | if length == 0 then "n/a" else p95 end)"),
  (if ($all | length) > 0 then
     ($all | map(.duration_ms) | max) as $max
     | first($all[] | select(.duration_ms == $max)) | "slowest \(.method) \(.path) \(.duration_ms)ms"
   else empty end)
'
