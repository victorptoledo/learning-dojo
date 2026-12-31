load /opt/dojo/k8s

pod='.spec.jobTemplate.spec.template.spec'

@test "the root file system is read-only and the UID is 10001" {
    policy default read_only_root
    run get default CronJob cleaner "$pod"' | (.containers[0].securityContext.runAsUser // .securityContext.runAsUser)'
    assert_output "10001"
}

@test "the Pods run as the chart's ServiceAccount" {
    run get default CronJob cleaner "$pod"'.serviceAccountName'
    assert_output "cleaner"
}

@test "the Role allows only list and delete on Pods" {
    run get default Role cleaner '[.rules[] | "\(.apiGroups | join(",")):\(.resources | join(",")):\(.verbs | sort | join(","))"] | join(" ")'
    assert_output ":pods:delete,list"
}

@test "the RoleBinding names the ServiceAccount in the release namespace" {
    run get default RoleBinding cleaner '"\(.roleRef.kind)/\(.roleRef.name) \([.subjects[] | "\(.kind)/\(.namespace)/\(.name)"] | join(","))"'
    assert_output "Role/cleaner ServiceAccount/preview/cleaner"
}

@test "without rbac.create there is no Role, and the rest stays" {
    run k8s norbac '[.[].kind] | sort | join(" ")'
    assert_output "CronJob ServiceAccount"
}

@test "another release in another namespace gets its own names" {
    run get other RoleBinding broom '"\(.metadata.namespace) \(.roleRef.name) \(.subjects[0].namespace)/\(.subjects[0].name)"'
    assert_output "staging broom staging/broom"
    run get other CronJob broom "$pod"'.serviceAccountName'
    assert_output "broom"
}
