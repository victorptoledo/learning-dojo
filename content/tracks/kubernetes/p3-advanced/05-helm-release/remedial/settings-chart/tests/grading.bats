load /opt/dojo/k8s

@test "public merges its settings with the defaults" {
    run get public ConfigMap portal '.data | tojson'
    assert_output '{"BANNER":"Closed on Sunday: see you Monday","PAGE_SIZE":"30","SHOW_PRICES":"true","THEME":"dark"}'
}

@test "there is no route by default" {
    run count default HTTPRoute
    assert_output "0"
}

@test "public has both hosts, in order" {
    run get public HTTPRoute portal '.spec.hostnames | join(" ")'
    assert_output "portal.example.com my.example.com"
}

@test "public goes through the Gateway to the Service" {
    run get public HTTPRoute portal '"\(.spec.parentRefs[0].name) \(.spec.rules | length) \(.spec.rules[0].backendRefs[0].name):\(.spec.rules[0].backendRefs[0].port)"'
    assert_output "public 1 portal:80"
}

@test "names and values are not fixed in the templates" {
    run get other ConfigMap intranet '.data.EXTRA'
    assert_output "1"
    run get other HTTPRoute intranet '"\(.spec.parentRefs[0].name) \(.spec.hostnames | join(" ")) \(.spec.rules[0].backendRefs[0].name)"'
    assert_output "inside intra.example.com intranet"
}
