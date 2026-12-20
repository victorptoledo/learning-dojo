#!/usr/bin/env bash
# Usage: parse.sh [FILE]
# Turns reverse-proxy access log lines into one JSON object per line. See README.md.
set -euo pipefail

if [ $# -gt 0 ]; then
    [ -r "$1" ] || { echo "parse: cannot read $1" >&2; exit 1; }
    exec < "$1"
fi

program=$(cat <<'JQ'
def months: {"Jan":"01","Feb":"02","Mar":"03","Apr":"04","May":"05","Jun":"06",
             "Jul":"07","Aug":"08","Sep":"09","Oct":"10","Nov":"11","Dec":"12"};
def iso:
  (capture("^(?<d>[0-9]{2})/(?<m>[A-Z][a-z]{2})/(?<y>[0-9]{4}):(?<hms>[0-9]{2}:[0-9]{2}:[0-9]{2}) (?<s>[+-])(?<oh>[0-9]{2})(?<om>[0-9]{2})$") // null) as $t
  | if $t == null or months[$t.m] == null then null
    else "\($t.y)-\(months[$t.m])-\($t.d)T\($t.hms)\($t.s)\($t.oh):\($t.om)" end;
def dash: if . == "-" then null else . end;
def ms: if . == "-" then null else tonumber * 1000 | round end;
def client($addr; $xff):
  ($trusted | split(" ") | map(select(length > 0))) as $proxies
  | if any($proxies[]; . == $addr) | not then $addr
    else
      ((if $xff == "-" or $xff == "" then [] else $xff | split(",") | map(gsub("^ +| +$"; "")) end) + [$addr]) as $chain
      | ([$chain | reverse[] | select(. as $hop | any($proxies[]; . == $hop) | not)] | .[0]) // $chain[0]
    end;
def redact:
  split("&")
  | map(. as $pair | ($pair | split("=")[0]) as $key
        | if ($key | ascii_downcase) as $k | ["token", "password", "secret", "api_key"] | any(. == $k)
          then "\($key)=REDACTED" else $pair end)
  | join("&");

(capture("^(?<addr>[^ ]+) [^ ]+ [^ ]+ \\[(?<t>[^]]+)\\] \"(?<method>[A-Z]+) (?<target>[^ \"]+) HTTP/[0-9.]+\" (?<status>[0-9]{3}) (?<bytes>[0-9]+|-) \"[^\"]*\" \"(?<ua>[^\"]*)\" rt=(?<rt>[0-9]+(\\.[0-9]+)?) urt=(?<urt>[0-9]+(\\.[0-9]+)?|-) cache=(?<cache>[A-Z]+|-) upstream=(?<up>[^ ]+) xff=\"(?<xff>[^\"]*)\"$") // null)
| if . == null then null
  else
    (.t | iso) as $time
    | (.target | index("?")) as $q
    | if $time == null then null
      else {
        time: $time,
        client: client(.addr; .xff),
        method: .method,
        path: (if $q then .target[:$q] else .target end),
        query: (if $q then .target[$q + 1:] | redact else null end),
        status: (.status | tonumber),
        bytes: (if .bytes == "-" then 0 else .bytes | tonumber end),
        ua: .ua,
        duration_ms: (.rt | ms),
        upstream_ms: (.urt | ms),
        cache: (.cache | dash),
        upstream: (.up | dash)
      } end
  end
JQ
)

results=$(jq -R -c --arg trusted "${TRUSTED_PROXIES:-}" "$program")
[ -n "$results" ] || exit 0
grep -v '^null$' <<< "$results" || true
skipped=$(grep -c '^null$' <<< "$results" || true)
if [ "$skipped" -gt 0 ]; then
    echo "parse: skipped $skipped malformed lines" >&2
fi
