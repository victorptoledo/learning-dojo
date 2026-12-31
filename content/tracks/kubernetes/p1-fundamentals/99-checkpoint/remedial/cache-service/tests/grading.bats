load /opt/dojo/k8s

@test "the Deployment runs one replica and recreates it" {
    run get manifests Deployment cache '"\(.spec.replicas) \(.spec.strategy.type)"'
    assert_output "1 Recreate"
}

@test "the selector matches the Pod labels" {
    policy manifests selectors
    run get manifests Deployment cache '.spec.template.metadata.labels["app.kubernetes.io/name"]'
    assert_output "cache"
}

@test "valkey 8.1 listens on the named port 6379" {
    run get manifests Deployment cache '.spec.template.spec.containers[0] | "\(.name) \(.image) \(.ports[0].name) \(.ports[0].containerPort)"'
    assert_output "valkey valkey/valkey:8.1 valkey 6379"
}

@test "both probes open the named port" {
    run get manifests Deployment cache '.spec.template.spec.containers[0] | "\(.readinessProbe.tcpSocket.port) \(.livenessProbe.tcpSocket.port)"'
    assert_output "valkey valkey"
}

@test "the resources are the agreed ones" {
    run get manifests Deployment cache '.spec.template.spec.containers[0].resources | "\(.requests.cpu) \(.requests.memory) \(.limits.memory)"'
    assert_output "50m 64Mi 128Mi"
}

@test "the Service maps 6379 to the named port" {
    run get manifests Service cache '"\(.spec.ports[0].port) \(.spec.ports[0].targetPort) \(.spec.type // "ClusterIP")"'
    assert_output "6379 valkey ClusterIP"
}
