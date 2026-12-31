load /opt/dojo/k8s

@test "green runs 3.1.0 with the label slot: green" {
    run get manifests Deployment docs-green '"\(.spec.template.spec.containers[0].image) \(.spec.template.metadata.labels.app) \(.spec.template.metadata.labels.slot)"'
    assert_output "ghcr.io/acme/docs:3.1.0 docs green"
}

@test "green is as large as blue and has the same probes, port and resources" {
    shape='.spec | "\(.replicas) \(.template.spec.containers[0] | del(.image) | tojson)"'
    blue=$(get manifests Deployment docs-blue "$shape")
    run get manifests Deployment docs-green "$shape"
    assert_output "$blue"
}

@test "each Deployment and each Service selects its own Pods" {
    policy manifests selectors
    policy manifests service_targets
    run get manifests Deployment docs-green '.spec.selector.matchLabels.slot'
    assert_output "green"
}

@test "docs-idle points at blue" {
    run get manifests Service docs-idle '"\(.spec.selector.app) \(.spec.selector.slot) \(.spec.ports[0].port) \(.spec.ports[0].targetPort)"'
    assert_output "docs blue 80 http"
}

@test "blue still runs 3.0.0 at full size" {
    run get manifests Deployment docs-blue '"\(.spec.replicas) \(.spec.template.spec.containers[0].image)"'
    assert_output "3 ghcr.io/acme/docs:3.0.0"
}
