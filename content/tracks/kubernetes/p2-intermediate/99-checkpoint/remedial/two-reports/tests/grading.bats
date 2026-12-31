load /opt/dojo/k8s

@test "support has the CronJob support-report" {
    run names support CronJob
    assert_output "support-report"
}

@test "each copy lives in its team's namespace" {
    run k8s sales '[.[].metadata.namespace] | unique | join(",")'
    assert_output "sales"
    run k8s support '[.[].metadata.namespace] | unique | join(",")'
    assert_output "support"
}

@test "sales runs on Mondays at 7:00 with report 1.5.0" {
    run k8s sales '.[] | select(.kind == "CronJob") | "\(.spec.schedule) | \(.spec.jobTemplate.spec.template.spec.containers[0].image) | \(.spec.suspend // false)"'
    assert_output "0 7 * * 1 | ghcr.io/acme/report:1.5.0 | false"
}

@test "support is suspended and keeps the schedule and the image" {
    run k8s support '.[] | select(.kind == "CronJob") | "\(.spec.schedule) | \(.spec.jobTemplate.spec.template.spec.containers[0].image) | \(.spec.suspend)"'
    assert_output "0 2 * * * | ghcr.io/acme/report:1.4.2 | true"
}

@test "the base has not changed, and both copies keep its other fields" {
    run yq '.metadata.name + " " + .spec.schedule' "$BATS_TEST_DIRNAME/../base/cronjob.yaml"
    assert_output "report 0 2 * * *"
    for team in sales support; do
        run k8s "$team" '.[] | select(.kind == "CronJob") | "\(.spec.concurrencyPolicy) \(.spec.timeZone) \(.spec.jobTemplate.spec.backoffLimit)"'
        assert_output "Forbid Etc/UTC 2"
    done
}
