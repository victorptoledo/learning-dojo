load /opt/dojo/devops

@test "the alert waits 10 minutes and reads the recorded rule" {
    run rule speed.rules.yml ShopTooSlow '"\(.for) \(.labels.severity) \(.expr | contains("job:http_requests_apdex:rate5m"))"'
    assert_output "10m page true"
}
