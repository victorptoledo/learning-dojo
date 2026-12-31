load /opt/dojo/k8s

@test "the Pod lives in playground and is labelled app=clock" {
    run get manifests Pod clock '"\(.metadata.namespace) \(.metadata.labels.app)"'
    assert_output "playground clock"
}

@test "runs busybox 1.37 in one container" {
    run get manifests Pod clock '[.spec.containers[] | "\(.name) \(.image)"] | join(",")'
    assert_output "clock busybox:1.37"
}

@test "runs date +%A" {
    run get manifests Pod clock '.spec.containers[0] | (.command // []) + (.args // []) | tojson'
    assert_output '["date","+%A"]'
}

@test "sets TZ to UTC" {
    run get manifests Pod clock '.spec.containers[0].env[]? | select(.name == "TZ") | .value'
    assert_output "UTC"
}

@test "is restarted only when it fails" {
    run get manifests Pod clock '.spec.restartPolicy'
    assert_output "OnFailure"
}
