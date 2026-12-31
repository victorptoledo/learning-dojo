load /opt/dojo/k8s

@test "the init container is write-page" {
    run get manifests Pod web '[.spec.initContainers[]?.name] | join(",")'
    assert_output "write-page"
}
