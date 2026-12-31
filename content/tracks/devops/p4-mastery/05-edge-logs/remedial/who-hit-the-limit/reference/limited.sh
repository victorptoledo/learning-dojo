#!/usr/bin/env bash
set -euo pipefail

jq -s -r '
    group_by(.client)
    | map(
        map(select(.status == 429)) as $refused
        | {
            client: .[0].client,
            all: length,
            refused: ($refused | length),
            top: ($refused | group_by(.path) | sort_by(-length, .[0].path) | .[0][0].path)
          }
      )
    | map(select(.refused > 0))
    | sort_by(-.refused, .client)
    | .[]
    | "\(.client) refused \(.refused) of \(.all) (\(100 * .refused / .all | round)%) top \(.top)"
' "${1:-/dev/stdin}"
