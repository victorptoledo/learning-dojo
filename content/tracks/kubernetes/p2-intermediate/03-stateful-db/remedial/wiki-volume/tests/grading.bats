load /opt/dojo/k8s

@test "one Pod at a time may use the claim, from the class standard" {
    run get manifests PersistentVolumeClaim wiki-pages '"\(.spec.accessModes | join(",")) \(.spec.storageClassName)"'
    assert_output "ReadWriteOncePod standard"
}

@test "the volume uses the claim" {
    run get manifests Deployment wiki '.spec.template.spec.volumes[] | select(.name == "pages") | "\(.persistentVolumeClaim.claimName) \(has("emptyDir"))"'
    assert_output "wiki-pages false"
}

@test "the wiki finds its pages in /var/lib/wiki" {
    run get manifests Deployment wiki '.spec.template.spec.containers[0].volumeMounts[] | select(.name == "pages") | "\(.mountPath) \(.readOnly // false)"'
    assert_output "/var/lib/wiki false"
}

@test "the old Pod leaves before the new one starts" {
    run get manifests Deployment wiki '"\(.spec.replicas // 1) \(.spec.strategy.type)"'
    assert_output "1 Recreate"
}

@test "the group 2000 owns the volume, and the Pod is still non-root" {
    run get manifests Deployment wiki '.spec.template.spec.securityContext | "\(.fsGroup) \(.runAsUser) \(.runAsNonRoot)"'
    assert_output "2000 2000 true"
}
