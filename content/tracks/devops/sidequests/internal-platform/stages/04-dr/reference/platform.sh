#!/usr/bin/env bash
# Usage: platform.sh COMMAND [ARGS] - the internal platform's tools, run from the repository root.
#   config render SERVICE ENV         the merged, checked configuration as JSON
#   config diff SERVICE ENV_A ENV_B   what differs between two environments
#   drift SERVICE ENV LIVE.json       what the running system changed
#   scan [--json] [--fail-on LEVEL]   unpinned images, plain secrets, vulnerable dependencies
#   dr status BACKUPS                 backups and restore tests against each service's RPO and RTO
#   dr drill SERVICE BACKUPS          restores the newest backup and records the test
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

# shellcheck disable=SC2016 # a jq program: its $s is jq's
RANK='def rank: . as $s | ["low", "medium", "high", "critical"] | index($s) + 1;'

rank() {
    case $1 in
        low) echo 1 ;; medium) echo 2 ;; high) echo 3 ;; critical) echo 4 ;; *) return 1 ;;
    esac
}

# version_lt A B: whether version A sorts before B, the way sort -V orders them.
version_lt() {
    [ "$1" != "$2" ] && [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | head -1)" = "$1" ]
}

# findings: one JSON object per finding: severity, rule, location, message.
findings() {
    local file
    for file in deploy/*.yaml; do
        [ -e "$file" ] || continue
        yq -o=json -I=0 '.' "$file" | jq -c --arg file "$file" '.. | objects | select(has("image")) | .image
            | select(test("@sha256:[0-9a-f]{64}$") | not)
            | {severity: "high", rule: "image-unpinned", location: $file,
               message: "\(.) is not pinned by digest"}'
    done
    while IFS= read -r file; do
        json "$file" | jq -c --arg file "$file" --arg ref "$SECRET_REF" '
            paths(type == "string") as $p
            | select($p[-1] | type == "string" and test("(password|secret|token|api[_-]?key)$"; "i"))
            | select(getpath($p) | test($ref) | not)
            | {severity: "critical", rule: "plain-secret", location: "\($file):\($p | map(tostring) | join("."))",
               message: "a secret value is written in the repository"}'
    done < <(find config -name '*.yaml' ! -path config/schema.yaml | LC_ALL=C sort)
    [ -f deps.lock ] && [ -f advisories.json ] || return 0
    local name version line id introduced fixed severity
    while IFS= read -r line; do
        line=${line%%#*}
        [[ $line =~ ^[[:space:]]*([A-Za-z0-9_.-]+)==([0-9A-Za-z.+-]+)[[:space:]]*$ ]] || continue
        name=${BASH_REMATCH[1]}
        version=${BASH_REMATCH[2]}
        # The fix comes last: an empty field in the middle would vanish when read splits on tabs.
        while IFS=$'\t' read -r id introduced severity fixed; do
            version_lt "$version" "$introduced" && continue
            [ -n "$fixed" ] && ! version_lt "$version" "$fixed" && continue
            jq -cn --arg s "$severity" --arg id "$id" --arg n "$name" --arg v "$version" --arg f "$fixed" \
                '{severity: $s, rule: "vulnerable-dependency", location: "deps.lock:\($n)",
                  message: ("\($n) \($v) is affected by \($id)" + (if $f == "" then ", no fix yet" else ", fixed in \($f)" end))}'
        done < <(jq -r --arg n "$name" '.[] | select(.package == $n)
                    | [.id, .affected.introduced, .severity, (.affected.fixed // "")] | @tsv' advisories.json)
    done < deps.lock
}

scan() {
    local as_json=0 fail_on=high
    while [ $# -gt 0 ]; do
        case $1 in
            --json) as_json=1 ;;
            --fail-on)
                if [ $# -lt 2 ] || ! rank "$2" > /dev/null; then
                    die 2 "--fail-on takes low, medium, high or critical"
                fi
                fail_on=$2
                shift
                ;;
            *) die 2 "unknown option: $1" ;;
        esac
        shift
    done
    local all
    all=$(findings | jq -s "$RANK"' sort_by(-(.severity | rank), .location, .rule, .message)')
    if [ "$as_json" -eq 1 ]; then
        jq . <<< "$all"
    else
        jq -r '.[] | "\(.severity) \(.rule) \(.location): \(.message)"' <<< "$all"
    fi
    local worst
    worst=$(jq -r --arg min "$fail_on" "$RANK"' [.[] | select((.severity | rank) >= ($min | rank))] | length' <<< "$all")
    [ "$worst" -eq 0 ]
}

now() {
    echo "${PLATFORM_NOW:-$(date +%s)}"
}

iso() {
    date -u -d "@$1" +%Y-%m-%dT%H:%M:%SZ
}

services() {
    find config/services -name '*.yaml' ! -name '*.*.yaml' -printf '%f\n' | sed 's/\.yaml$//' | LC_ALL=C sort
}

dr_status() {
    [ $# -eq 1 ] || die 2 "usage: platform.sh dr status BACKUPS"
    local dir=$1 service policy line bad=0
    [ -f "$dir/catalog.json" ] || die 2 "no catalog.json in $dir"
    local restores='[]'
    [ -f "$dir/restores.json" ] && restores=$(cat "$dir/restores.json")
    while IFS= read -r service; do
        policy=$(render "$service" production | jq -c .dr)
        line=$(jq -r --arg s "$service" --argjson p "$policy" --argjson now "$(now)" --argjson restores "$restores" '
            [.[] | select(.service == $s)] as $copies
            | ($copies | map(.taken_at) | max) as $newest
            | [$copies[] | select(.taken_at == $newest)] as $latest
            | ([$restores[] | select(.service == $s and .ok)] | sort_by(.tested_at) | last) as $test
            | [
                (if $newest == null or ($now - ($newest | fromdateiso8601)) > $p.rpo_minutes * 60 then "rpo" else empty end),
                (if ($latest | map(select(.region != $p.primary_region)) | length) == 0 then "no-copy" else empty end),
                (if ($latest | map(select(.immutable == true)) | length) == 0 then "mutable" else empty end),
                (if $test == null or ($now - ($test.tested_at | fromdateiso8601)) > $p.restore_test_days * 86400 then "untested" else empty end),
                (if $test != null and $test.seconds > $p.rto_minutes * 60 then "rto" else empty end)
              ]
            | if length == 0 then "\($s): ok" else "\($s): \(join(", "))" end' "$dir/catalog.json")
        [ "${line##*: }" = ok ] || bad=1
        echo "$line"
    done < <(services)
    return "$bad"
}

dr_drill() {
    [ $# -eq 2 ] || die 2 "usage: platform.sh dr drill SERVICE BACKUPS"
    local service=$1 dir=$2 policy entry file sum started tmp ok=true reason="" seconds
    [ -f "$dir/catalog.json" ] || die 2 "no catalog.json in $dir"
    policy=$(render "$service" production | jq -c .dr)
    # The newest backup, from the copy in the primary region.
    entry=$(jq -c --arg s "$service" --arg r "$(jq -r .primary_region <<< "$policy")" \
        '[.[] | select(.service == $s and .region == $r)] | sort_by(.taken_at) | last // empty' "$dir/catalog.json")
    [ -n "$entry" ] || die 2 "no backup of $service in the primary region"
    file=$dir/files/$(jq -r .file <<< "$entry")
    started=$(date +%s)
    tmp=$(mktemp -d)
    if [ ! -f "$file" ]; then
        ok=false reason="the backup file is missing"
    elif sum=$(sha256sum "$file" | cut -d' ' -f1) && [ "$sum" != "$(jq -r .sha256 <<< "$entry")" ]; then
        ok=false reason="checksum mismatch"
    elif ! tar -xzf "$file" -C "$tmp" 2> /dev/null; then
        ok=false reason="the archive does not extract"
    elif [ ! -s "$tmp/dump.sql" ]; then
        ok=false reason="no dump.sql in the backup"
    fi
    seconds=$(($(date +%s) - started))
    rm -rf "$tmp"
    local restores='[]' record
    [ -f "$dir/restores.json" ] && restores=$(cat "$dir/restores.json")
    record=$(jq -n --arg s "$service" --arg f "$(jq -r .file <<< "$entry")" --arg at "$(iso "$(now)")" \
        --argjson ok "$ok" --argjson sec "$seconds" '{service: $s, file: $f, tested_at: $at, ok: $ok, seconds: $sec}')
    # Failed drills are recorded too: they are the ones worth knowing about.
    jq --argjson r "$record" '. + [$r]' <<< "$restores" > "$dir/restores.json.tmp"
    mv "$dir/restores.json.tmp" "$dir/restores.json"
    if [ "$ok" = true ]; then
        echo "drill $service: restored $(jq -r .file <<< "$entry") in ${seconds}s"
    else
        echo "drill $service: FAILED, $reason" >&2
        return 1
    fi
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
    scan) scan "$@" ;;
    dr)
        [ $# -ge 1 ] || die 2 "usage: platform.sh dr status|drill ..."
        sub=$1
        shift
        case $sub in
            status) dr_status "$@" ;;
            drill) dr_drill "$@" ;;
            *) die 2 "unknown dr command: $sub" ;;
        esac
        ;;
    *) die 2 "unknown command: $command" ;;
esac
