load /opt/dojo/devops

@test "the rules are in their two groups" {
    run yaml speed.rules.yml '.groups[] | "\(.name): \([.rules[] | .record // .alert] | sort | join(" "))"'
    assert_line "speed-recordings: job:http_request_duration_seconds:mean5m job:http_requests_apdex:rate5m job:http_requests_fast:ratio_rate5m"
    assert_line "speed-alerts: ShopTooSlow"
}
