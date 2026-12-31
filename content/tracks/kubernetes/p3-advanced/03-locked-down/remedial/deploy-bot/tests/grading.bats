load /opt/dojo/k8s

@test "the Role allows get, list, watch and patch on Deployments only" {
    run get manifests Role deploy-bot '.metadata.namespace + " " + ([.rules[] | "\(.apiGroups | join(",")):\(.resources | join(",")):\(.verbs | sort | join(","))"] | join(" "))'
    assert_output "shop apps:deployments:get,list,patch,watch"
}

@test "the RoleBinding gives the Role to the ServiceAccount" {
    obj manifests ServiceAccount deploy-bot > /dev/null
    run get manifests RoleBinding deploy-bot '"\(.metadata.namespace) \(.roleRef.kind)/\(.roleRef.name) \([.subjects[] | "\(.kind)/\(.namespace)/\(.name)"] | join(","))"'
    assert_output "shop Role/deploy-bot ServiceAccount/shop/deploy-bot"
}

@test "there is no ClusterRole" {
    run count manifests ClusterRole
    assert_output "0"
}

@test "the policy selects the cache, for ingress only" {
    run get manifests NetworkPolicy cache '"\(.metadata.namespace) \(.spec.podSelector.matchLabels | tojson) \(.spec.policyTypes | join(","))"'
    assert_output 'shop {"app.kubernetes.io/name":"cache"} Ingress'
}

@test "only the cart Pods of the namespace may connect, on 6379" {
    run get manifests NetworkPolicy cache '[.spec.ingress[] | "\(.from // [] | tojson) \([.ports[]? | "\(.protocol // "TCP")/\(.port)"] | join(","))"] | join(" ")'
    assert_output '[{"podSelector":{"matchLabels":{"app.kubernetes.io/name":"cart"}}}] TCP/6379'
}
