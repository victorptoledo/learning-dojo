load /opt/dojo/k8s

@test "the traffic goes to green" {
    run get manifests Service docs '.spec.selector | "\(.app) \(.slot)"'
    assert_output "docs green"
}
