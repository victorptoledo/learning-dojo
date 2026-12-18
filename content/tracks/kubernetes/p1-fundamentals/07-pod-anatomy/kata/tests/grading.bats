load /opt/dojo/k8s

renderer='.spec.containers[] | select(.name == "renderer")'

@test "every namespaced object is in billing" {
    run k8s manifests '[.[] | select(.kind != "Namespace") | .metadata.namespace] | unique | join(",")'
    assert_output "billing"
}

@test "the Pod carries the name and part-of labels" {
    run get manifests Pod invoice-renderer '.metadata.labels | "\(.["app.kubernetes.io/name"]) \(.["app.kubernetes.io/part-of"])"'
    assert_output "invoice-renderer billing"
}

@test "wait-for-db runs first and waits on the postgres Service by its DNS name" {
    run get manifests Pod invoice-renderer '.spec.initContainers[0] | "\(.name) \(.image) \(.restartPolicy // "-")"'
    assert_output "wait-for-db busybox:1.37 -"
    run get manifests Pod invoice-renderer '.spec.initContainers[0] | (.command // []) + (.args // []) | join(" ")'
    assert_output --partial "postgres.billing.svc.cluster.local"
    assert_output --partial "5432"
}

@test "log-shipper is a native sidecar declared after wait-for-db" {
    run get manifests Pod invoice-renderer '[.spec.initContainers[] | "\(.name):\(.restartPolicy // "-")"] | join(" ")'
    assert_output "wait-for-db:- log-shipper:Always"
}

@test "only renderer is an app container" {
    run get manifests Pod invoice-renderer '[.spec.containers[].name] | join(" ")'
    assert_output "renderer"
}

@test "the sidecar reads the logs volume, the app writes it, and it is an emptyDir" {
    run get manifests Pod invoice-renderer '[.spec.initContainers[] | select(.name == "log-shipper") | .volumeMounts[] | select(.name == "logs") | "\(.mountPath) \(.readOnly // false)"] | join(",")'
    assert_output "/var/log/app true"
    run get manifests Pod invoice-renderer "$renderer"' | [.volumeMounts[] | select(.name == "logs") | "\(.mountPath) \(.readOnly // false)"] | join(",")'
    assert_output "/var/log/app false"
    run get manifests Pod invoice-renderer '.spec.volumes[] | select(.name == "logs") | has("emptyDir")'
    assert_output "true"
}

@test "the smtp-credentials Secret is mounted as read-only files with mode 0400" {
    run get manifests Pod invoice-renderer '.spec.volumes[] | select(.name == "smtp") | .secret | "\(.secretName) \(.defaultMode)"'
    # yq reads `0400` as 400; Kubernetes reads it as octal (256). Both mean 0400 here.
    assert_output --regexp '^smtp-credentials (256|400)$'
    run get manifests Pod invoice-renderer "$renderer"' | .volumeMounts[] | select(.name == "smtp") | "\(.mountPath) \(.readOnly)"'
    assert_output "/etc/smtp true"
}

@test "no secret value reaches the environment" {
    run get manifests Pod invoice-renderer '[.spec | (.initContainers // []) + .containers | .[] | .env[]? | select(.valueFrom.secretKeyRef)] | length'
    assert_output "0"
}

@test "POD_NAMESPACE comes from the downward API" {
    run get manifests Pod invoice-renderer "$renderer"' | .env[]? | select(.name == "POD_NAMESPACE") | .valueFrom.fieldRef.fieldPath'
    assert_output "metadata.namespace"
}

@test "the Pod is Guaranteed: every container has requests equal to limits" {
    run get manifests Pod invoice-renderer '[.spec | (.initContainers // []) + .containers | .[] | select(.resources.requests.cpu == null or .resources.requests.memory == null or .resources.requests.cpu != .resources.limits.cpu or .resources.requests.memory != .resources.limits.memory) | .name] | join(" ")'
    assert_output ""
}

@test "the grace period is 45 seconds" {
    run get manifests Pod invoice-renderer '.spec.terminationGracePeriodSeconds'
    assert_output "45"
}
