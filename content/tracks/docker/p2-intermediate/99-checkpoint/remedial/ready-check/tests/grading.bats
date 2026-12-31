load /opt/dojo/facts

@test "checks the oven every two seconds, in exec form" {
    run image_healthcheck
    assert_output "CMD test -f /tmp/hot"
    run image_jq '.Config.Healthcheck.Interval / 1000000000'
    assert_output "2"
}

@test "runs as baker" {
    run image_user
    assert_output --regexp '^(baker|10001)(:.*)?$'
    run container_logs
    assert_line "heating as 10001"
    assert_line "the oven is hot"
}

@test "starts the script with an exec-form CMD" {
    run image_jq '.Config.Cmd | join(" ")'
    assert_output "sh /app/bakery.sh"
}

@test "compose builds the bakery and restarts it" {
    run compose_jq '.services.bakery | "\(.build.context != null) \(.restart)"'
    assert_output "true unless-stopped"
}

@test "the waiter waits until the bakery is healthy" {
    run compose_jq '.services.waiter | "\(.image) \(.command | join("|"))"'
    assert_output "alpine:3.24 echo|table for two"
    run compose_jq '.services.waiter.depends_on.bakery.condition'
    assert_output "service_healthy"
}

@test "the bread is in a named volume" {
    run compose_jq '.services.bakery.volumes // [] | map("\(.type) \(.source) \(.target)") | join(",")'
    assert_output "volume bread /bread"
    run compose_jq '.volumes | has("bread")'
    assert_output "true"
}
