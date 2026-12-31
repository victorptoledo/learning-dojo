load /opt/dojo/k8s

@test "site is an emptyDir volume" {
    run get manifests Pod web '.spec.volumes[]? | select(.name == "site") | has("emptyDir")'
    assert_output "true"
}

@test "write-page writes the message to /site/index.html" {
    run get manifests Pod web '.spec.initContainers[]? | select(.name == "write-page") | "\(.image) \((.command // []) + (.args // []) | join(" "))"'
    assert_output --partial "busybox:1.37 "
    assert_output --partial "MESSAGE"
    assert_output --partial "/site/index.html"
}

@test "write-page is a normal init container, not a sidecar" {
    run get manifests Pod web '.spec.initContainers[]? | select(.name == "write-page") | .restartPolicy // "none"'
    assert_output "none"
}

@test "MESSAGE comes from the ConfigMap" {
    run get manifests Pod web '.spec.initContainers[]?.env[]? | select(.name == "MESSAGE") | .valueFrom.configMapKeyRef | "\(.name)/\(.key)"'
    assert_output "greeting/message"
    policy manifests config_refs
}

@test "write-page can write to the volume" {
    run get manifests Pod web '.spec.initContainers[]?.volumeMounts[]? | "\(.name) \(.mountPath) \(.readOnly // false)"'
    assert_output "site /site false"
}

@test "nginx serves the volume read-only" {
    run get manifests Pod web '.spec.containers[] | select(.name == "nginx") | .volumeMounts[]? | "\(.name) \(.mountPath) \(.readOnly // false)"'
    assert_output "site /usr/share/nginx/html true"
}
