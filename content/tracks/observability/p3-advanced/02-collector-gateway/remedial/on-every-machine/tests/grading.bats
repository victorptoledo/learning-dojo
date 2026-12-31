load /opt/dojo/devops

defs='
def kind: split("/")[0];
def pipelines: .service.pipelines | to_entries;
def one($type): [.processors | to_entries[] | select(.key | kind == $type) | .value];
'

ask() { yaml agent.yaml "$defs $1" -c; }

@test "every component is defined and used" {
    run ask '. as $c
        | [pipelines[].value | .receivers[]?, .processors[]?, .exporters[]?] | unique
        | . as $used
        | ([$c.receivers, $c.processors, $c.exporters] | map(. // {} | keys) | add | unique) as $defined
        | (($used - $defined)[] | "\(.) is used but not defined"), (($defined - $used)[] | "\(.) is defined but not used")'
    assert_success
    assert_output ""
}

@test "the machine is measured every 30 seconds" {
    run ask '.receivers | to_entries[] | select(.key | kind == "hostmetrics") | .value | "\(.collection_interval) \(.scrapers | keys | sort | join(","))"'
    assert_output "30s cpu,filesystem,memory"
}

@test "three pipelines go from their receivers to the gateway" {
    run ask 'pipelines | sort_by(.key)[] | "\(.key | kind): \(.value.receivers | map(kind) | sort | join(",")) > \(.value.exporters | join(","))"'
    assert_output "logs: otlp > otlp_http/gateway
metrics: hostmetrics,otlp > otlp_http/gateway
traces: otlp > otlp_http/gateway"
}

@test "memory is limited first, everywhere" {
    run ask '[pipelines[].value.processors[0] // "" | kind] | unique | join(",")'
    assert_output "memory_limiter"
    run ask 'one("memory_limiter") | map((.check_interval != null) and ((.limit_mib // .limit_percentage) != null)) | all and length > 0'
    assert_output "true"
}

@test "every pipeline adds the name of the machine, and programs win" {
    run ask '[pipelines[].value.processors // [] | map(kind) | index("resourcedetection") != null] | all and length == 3'
    assert_output "true"
    run ask 'one("resourcedetection")[0] | "\(.detectors | sort | join(",")) \(.override)"'
    assert_output "env,system false"
}

@test "only the logs are filtered, below INFO" {
    run ask '[pipelines[] | select(.value.processors // [] | map(kind) | index("filter")) | .key | kind] | join(",")'
    assert_output "logs"
    run ask '[one("filter")[] | .. | strings] | join(" ") | gsub(" +"; " ")'
    assert_output --partial "severity_number < SEVERITY_NUMBER_INFO"
}

@test "an agent does not sample" {
    run ask '[.processors | keys[] | select(test("sampl"))] | join(",")'
    assert_success
    assert_output ""
}

@test "the queue and the patience have a limit" {
    run ask '.exporters["otlp_http/gateway"] | "\(.sending_queue.queue_size) \(.sending_queue.enabled != false) \(.retry_on_failure.max_elapsed_time)"'
    assert_output --regexp '^1000 true (5m|5m0s|300s)$'
    run ask '.exporters["otlp_http/gateway"].endpoint'
    assert_output "https://gateway.internal:4318"
}
