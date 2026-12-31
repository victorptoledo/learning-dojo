#!/usr/bin/env bash
# Usage: order.sh [DRINK] [SIZE] [EXTRA...]
drink=${1:-coffee}
size=${2:-medium}
extras=$(($# - 2))

if [ "$extras" -gt 1 ]; then
    echo "1 $size $drink with $extras extras"
elif [ "$extras" -eq 1 ]; then
    echo "1 $size $drink with 1 extra"
else
    echo "1 $size $drink"
fi
