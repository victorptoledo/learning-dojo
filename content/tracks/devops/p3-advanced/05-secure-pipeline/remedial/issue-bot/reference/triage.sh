#!/usr/bin/env bash
# Prints the label for an issue title.
set -euo pipefail
title=${1:?usage: triage.sh TITLE}
case "${title,,}" in
    *error* | *crash* | *broken*) echo bug ;;
    *) echo question ;;
esac
