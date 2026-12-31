load /opt/dojo/k8s

@test "declares the Namespace playground" {
    run names manifests Namespace
    assert_output "playground"
}
