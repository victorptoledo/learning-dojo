load /opt/dojo/k8s

@test "the CPU request fits on a node" {
    run get manifests Deployment mailer '.spec.template.spec.containers[0].resources.requests.cpu | tostring'
    assert_output --regexp '^(200m|0\.2)$'
}
