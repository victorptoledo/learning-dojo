#!/usr/bin/env bash
# Usage: loose.sh DIR
if [ ! -d "${1:-}" ]; then
    echo "loose.sh: '${1:-}' is not a directory" >&2
    exit 2
fi
cd -- "$1" || exit 2

# %P is the path without the start. Every line ends with a zero byte first,
# so that a line break in a name can be replaced.
report=$(
    find . -mindepth 1 \
        \( -type f -perm -o=w -printf 'HIGH writable %P\0' \) , \
        \( -type d -perm -o=w ! -perm -1000 -printf 'HIGH open-dir %P\0' \) , \
        \( -type f -perm /6000 -perm /111 -printf 'MEDIUM suid %P\0' \) , \
        \( -type f \( -name '*.key' -o -name '*.pem' -o -name id_rsa -o -name id_ed25519 \) \
            -perm /066 -printf 'HIGH private-key %P\0' \) |
        tr '\n\0' '?\n' | LC_ALL=C sort
)

[ -n "$report" ] || exit 0
printf '%s\n' "$report"
if grep -q '^HIGH' <<<"$report"; then
    exit 1
fi
