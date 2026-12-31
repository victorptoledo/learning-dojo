load /opt/dojo/k8s

@test "sales has the CronJob sales-report" {
    run names sales CronJob
    assert_output "sales-report"
}
