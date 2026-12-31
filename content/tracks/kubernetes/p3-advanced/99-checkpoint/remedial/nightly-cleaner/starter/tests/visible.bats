load /opt/dojo/k8s

@test "the Pods meet the restricted profile" {
    policy default restricted
}
