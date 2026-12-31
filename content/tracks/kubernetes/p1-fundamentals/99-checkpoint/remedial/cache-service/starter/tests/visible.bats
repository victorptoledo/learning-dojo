load /opt/dojo/k8s

@test "the Service cache reaches the Pods" {
    obj manifests Service cache > /dev/null
    policy manifests service_targets
}
