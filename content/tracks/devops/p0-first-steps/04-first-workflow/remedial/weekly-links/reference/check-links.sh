#!/usr/bin/env bash
# Prints every web link in the Markdown files of a folder that does not answer.
set -euo pipefail
dir=${1:?usage: check-links.sh DIR}
status=0
while read -r url; do
    if ! curl -fsSL --max-time 10 -o /dev/null "$url"; then
        echo "dead: $url"
        status=1
    fi
done < <(grep -rhoE 'https?://[^) ]+' --include='*.md' "$dir" | sort -u)
exit "$status"
