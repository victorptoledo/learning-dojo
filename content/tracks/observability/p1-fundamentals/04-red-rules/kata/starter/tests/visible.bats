load /opt/dojo/devops

@test "the request rate reads the counter over 5 minutes" {
    run rule red.rules.yml job_route:http_requests:rate5m '.expr'
    assert_output --partial "http_requests_total"
    assert_output --partial "[5m]"
}
