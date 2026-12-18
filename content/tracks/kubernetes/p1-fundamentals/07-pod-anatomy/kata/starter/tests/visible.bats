load /opt/dojo/k8s

@test "the Pod lives in the billing namespace" {
    run get manifests Pod invoice-renderer '.metadata.namespace'
    assert_output "billing"
}
