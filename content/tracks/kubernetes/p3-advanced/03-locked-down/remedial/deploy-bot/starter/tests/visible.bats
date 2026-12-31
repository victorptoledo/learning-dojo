load /opt/dojo/k8s

@test "nobody is bound to cluster-admin" {
    policy manifests least_privilege
    run count manifests ClusterRoleBinding
    assert_output "0"
}
