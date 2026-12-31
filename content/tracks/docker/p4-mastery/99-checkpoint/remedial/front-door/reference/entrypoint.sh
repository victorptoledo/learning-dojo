#!/bin/sh
# Checks the settings, writes /tmp/radio.conf and hands over to the command.
set -eu

if [ -z "${STATION:-}" ]; then
    echo "entrypoint: STATION is required" >&2
    exit 64
fi

cat > /tmp/radio.conf << EOF
station=$STATION
volume=${VOLUME_LEVEL:-5}
EOF

exec "$@"
