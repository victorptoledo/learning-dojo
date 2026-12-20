#!/usr/bin/env bash
# Usage: platform.sh COMMAND [ARGS] - the internal platform's tools, run from the repository root.
#   config render SERVICE ENV         the merged, checked configuration as JSON
#   config diff SERVICE ENV_A ENV_B   what differs between two environments
#   drift SERVICE ENV LIVE.json       what the running system changed
set -euo pipefail

die() {
    local code=$1
    shift
    echo "platform: $*" >&2
    exit "$code"
}

SECRET_REF='^\$\{secret:[a-z0-9-]+\}$'

# json FILE: a YAML file as JSON ({} for an empty file).
json() {
    yq -o=json '. // {}' "$1"
}

# render SERVICE ENV: the merged configuration, unchecked. Later files win; objects merge
# key by key, lists and values are replaced whole.
render() {
    local service=$1 env=$2 files=()
    if ! [[ $service =~ ^[a-z][a-z0-9-]*$ ]] || [ ! -f "config/services/$service.yaml" ]; then
        die 2 "unknown service: $service"
    fi
    if ! [[ $env =~ ^[a-z][a-z0-9-]*$ ]] || [ ! -f "config/env/$env.yaml" ]; then
        die 2 "unknown environment: $env"
    fi
    files=(config/base.yaml "config/env/$env.yaml" "config/services/$service.yaml")
    [ -f "config/services/$service.$env.yaml" ] && files+=("config/services/$service.$env.yaml")
    local f
    for f in "${files[@]}"; do json "$f"; done | jq -s 'reduce .[] as $layer ({}; . * $layer)'
}

# check: the problems of a rendered configuration on stdin, one per line, in schema order.
check() {
    jq -r --argjson schema "$(json config/schema.yaml)" --arg ref "$SECRET_REF" '
        . as $config
        | $schema.required | to_entries[]
        | .key as $path | .value as $type
        | ($config | getpath($path | split("."))) as $value
        | if $value == null then "missing \($path)"
          elif $type == "secret" then
              (if ($value | type) == "string" and ($value | test($ref)) then empty
               else "\($path) must be a secret reference" end)
          elif ($value | type) != $type then "\($path) must be a \($type)"
          else empty end'
}

# leaves: "path<TAB>json value" for every leaf of the JSON on stdin; lists count as leaves.
leaves() {
    jq -r 'paths(type != "object") as $p
        | select(($p | map(type) | index("number")) == null)
        | "\($p | join("."))\t\(getpath($p) | tojson)"' | LC_ALL=C sort
}

config_render() {
    [ $# -eq 2 ] || die 2 "usage: platform.sh config render SERVICE ENV"
    local rendered problems
    rendered=$(render "$1" "$2")
    problems=$(check <<< "$rendered")
    if [ -n "$problems" ]; then
        while IFS= read -r problem; do
            echo "platform: $1 $2: $problem" >&2
        done <<< "$problems"
        exit 1
    fi
    jq -S . <<< "$rendered"
}

config_diff() {
    [ $# -eq 3 ] || die 2 "usage: platform.sh config diff SERVICE ENV_A ENV_B"
    local a b
    a=$(render "$1" "$2" | leaves)
    b=$(render "$1" "$3" | leaves)
    LC_ALL=C join -t $'\t' -a 1 -a 2 -e '<none>' -o 0,1.2,2.2 <(echo "$a") <(echo "$b") |
        awk -F'\t' '$2 != $3 {
            if ($2 == "<none>") print "+ " $1 ": " $3
            else if ($3 == "<none>") print "- " $1 ": " $2
            else print "~ " $1 ": " $2 " -> " $3
        }'
}

drift() {
    [ $# -eq 3 ] || die 2 "usage: platform.sh drift SERVICE ENV LIVE.json"
    local service=$1 env=$2 live=$3 desired actual ignore
    [ -f "$live" ] || die 2 "no such file: $live"
    jq -e 'type == "object"' "$live" > /dev/null 2>&1 || die 2 "$live is not a JSON object"
    desired=$(render "$service" "$env")
    [ -z "$(check <<< "$desired")" ] || die 2 "$service $env does not render: run config render"
    ignore=$(grep -v '^\s*\(#\|$\)' config/drift-ignore.txt 2> /dev/null || true)
    # Secrets are references on one side and values on the other: compare only that a value
    # is there, and never print it.
    actual=$(jq --argjson desired "$desired" --arg ref "$SECRET_REF" '
        reduce ($desired | paths(type == "string" and test($ref))) as $p (.;
            if getpath($p) != null and getpath($p) != "" then setpath($p; $desired | getpath($p)) else . end)' "$live")
    local report
    report=$(LC_ALL=C join -t $'\t' -a 1 -a 2 -e '<none>' -o 0,1.2,2.2 <(leaves <<< "$desired") <(leaves <<< "$actual") |
        IGNORE=$ignore awk -F'\t' '
            BEGIN { n = split(ENVIRON["IGNORE"], prefixes, "\n") }
            {
                for (i = 1; i <= n; i++) if (prefixes[i] != "" && index($1, prefixes[i]) == 1) next
                if ($2 == $3) next
                secret = ($2 ~ /^"\$\{secret:/)
                if ($3 == "<none>") print "missing " $1 (secret ? "" : " (want " $2 ")")
                else if ($2 == "<none>") print "unexpected " $1
                else print "changed " $1 ": " $2 " -> " $3
            }')
    if [ -z "$report" ]; then
        echo "$service $env: no drift"
        return 0
    fi
    echo "$report"
    echo "$service $env: $(wc -l <<< "$report" | tr -d ' ') drifted"
    return 1
}

[ $# -ge 1 ] || die 2 "usage: platform.sh COMMAND [ARGS]"
[ -d config ] || die 2 "run platform.sh from the platform repository (no config/ here)"
command=$1
shift
case $command in
    config)
        [ $# -ge 1 ] || die 2 "usage: platform.sh config render|diff ..."
        sub=$1
        shift
        case $sub in
            render) config_render "$@" ;;
            diff) config_diff "$@" ;;
            *) die 2 "unknown config command: $sub" ;;
        esac
        ;;
    drift) drift "$@" ;;
    *) die 2 "unknown command: $command" ;;
esac
