load /opt/dojo/devops

@test "the ratios are built from the recorded rates" {
    for name in job_route:http_errors_per_request:ratio_rate5m job:http_errors_per_request:ratio_rate5m; do
        run rule red.rules.yml "$name" '.expr'
        assert_output --partial "job_route:http_errors:rate5m"
        assert_output --partial "job_route:http_requests:rate5m"
        refute_output --partial "http_requests_total"
    done
}
