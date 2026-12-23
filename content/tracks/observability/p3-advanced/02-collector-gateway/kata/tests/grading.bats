load /opt/dojo/devops

config=otelcol.yaml

# Shared jq definitions: `kind` is a component's type, without its /label.
defs='
def kind: split("/")[0];
def pipelines: .service.pipelines | to_entries;
def signal: .key | kind;
# The processors, in order, from the pipeline that receives otlp to the one with the exporter.
def upstream($name; $seen):
    . as $c
    | .service.pipelines[$name] as $p
    | [$p.receivers[]? as $r | $c | pipelines[] | select(.value.exporters | index($r)) | .key
       | select(. as $k | $seen | index($k) | not)] as $before
    | (if ($before | length) > 0 then ($before[0] as $b | $c | upstream($b; $seen + [$b])) else [] end)
      + ($p.processors // []);
def to($exporter): [pipelines[] | select(.value.exporters | index($exporter)) | .key];
def path($exporter): . as $c | to($exporter)[0] as $name | $c | upstream($name; [$name]);
def kinds: map(kind);
'

ask() { yaml "$config" "$defs $1" -c; }

@test "every component is defined and used" {
    run ask '. as $c
        | [pipelines[].value | .receivers[]?, .processors[]?, .exporters[]?] + (.service.extensions // []) | unique
        | . as $used
        | ([$c.receivers, $c.processors, $c.exporters, $c.connectors, $c.extensions] | map(. // {} | keys) | add | unique) as $defined
        | (($used - $defined)[] | "\(.) is used but not defined"), (($defined - $used)[] | "\(.) is defined but not used")'
    assert_success
    assert_output ""
}

@test "each connector ends one pipeline and starts another" {
    run ask '. as $c | (.connectors // {} | keys[]) as $k
        | select(([$c | pipelines[].value.exporters[]? | select(. == $k)] | length) == 0
              or ([$c | pipelines[].value.receivers[]? | select(. == $k)] | length) == 0) | $k'
    assert_success
    assert_output ""
    run ask '.connectors | keys | map(kind) | sort | join(",")'
    assert_output "forward,span_metrics"
}

@test "pipelines that receive otlp limit memory first" {
    run ask 'pipelines[] | select(.value.receivers | index("otlp")) | select((.value.processors // [""])[0] | kind != "memory_limiter") | .key'
    assert_success
    assert_output ""
    run ask '[.processors | to_entries[] | select(.key | kind == "memory_limiter") | .value | (.check_interval != null) and ((.limit_percentage // .limit_mib) != null)] | all and length > 0'
    assert_output "true"
}

@test "span metrics count everything except health checks, before sampling" {
    run ask 'path("span_metrics") | kinds | (index("filter") != null) and (index("tail_sampling") == null)'
    assert_output "true"
    run ask '.connectors.span_metrics.dimensions | map(.name) | index("http.route") != null'
    assert_output "true"
}

@test "the filter drops the health checks" {
    run ask '[.processors | to_entries[] | select(.key | kind == "filter") | .value | .. | strings] | join(" ")'
    assert_output --partial "url.path"
    assert_output --partial "/healthz"
}

@test "exported traces are filtered, sampled and redacted" {
    run ask 'path("otlp_http/traces") | kinds | (index("filter") < index("tail_sampling")) and (index("attributes") != null)'
    assert_output "true"
}

@test "tail sampling keeps errors, slow traces and 5% of the rest" {
    run ask '.processors | to_entries[] | select(.key | kind == "tail_sampling") | .value | "\(.decision_wait) \(.policies | map(.type) | sort | join(","))"'
    assert_output "10s latency,probabilistic,status_code"
    run ask '.processors | to_entries[] | select(.key | kind == "tail_sampling") | .value.policies
        | [(.[] | select(.type == "status_code") | .status_code.status_codes | join("+")),
           (.[] | select(.type == "latency") | .latency.threshold_ms),
           (.[] | select(.type == "probabilistic") | .probabilistic.sampling_percentage)] | map(tostring) | join(" ")'
    assert_output "ERROR 2000 5"
}

@test "traces and logs lose the private attributes" {
    for exporter in otlp_http/traces otlp_http/logs; do
        run ask "path(\"$exporter\") as \$path | [.processors | to_entries[] | select(.key as \$k | (\$k | kind == \"attributes\") and (\$path | index(\$k))) | .value.actions[] | select(.action == \"delete\") | .key] | unique | join(\",\")"
        assert_output "http.request.header.authorization,user.email"
    done
}

@test "metrics are both received and derived from spans" {
    run ask 'to("otlp_http/metrics") as $p | [.service.pipelines[$p[]].receivers[]] | unique | join(",")'
    assert_output "otlp,span_metrics"
}

@test "all exporters batch in their queue, and no batch processor is left" {
    run ask '.exporters | to_entries[] | select(.value.sending_queue | type != "object" or (has("batch") | not) or .enabled == false) | .key'
    assert_success
    assert_output ""
    run ask '[.processors // {} | keys[] | select(kind == "batch")] | length'
    assert_output "0"
}

@test "traces and logs wait on disk and never give up" {
    run ask '. as $c | .exporters | to_entries[] | select(.key != "otlp_http/metrics")
        | select((.value.sending_queue.storage // "" | kind != "file_storage")
              or ((.value.sending_queue.storage as $s | $c.service.extensions | index($s)) == null)
              or (.value.retry_on_failure.max_elapsed_time | tostring | test("^0s?$") | not)) | .key'
    assert_success
    assert_output ""
}

@test "the tokens come from the environment" {
    run ask '"\(.exporters["otlp_http/traces"].headers.authorization) \(.exporters["otlp_http/logs"].headers.authorization)"'
    assert_output --partial '${env:TRACES_TOKEN}'
    assert_output --partial '${env:LOGS_TOKEN}'
    run grep -n "7f3a91c2" "$config"
    assert_failure
}
