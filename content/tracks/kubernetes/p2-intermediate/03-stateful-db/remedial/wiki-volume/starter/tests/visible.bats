load /opt/dojo/k8s

@test "claims 5Gi for the pages" {
    run get manifests PersistentVolumeClaim wiki-pages '.spec.resources.requests.storage'
    assert_output "5Gi"
}
