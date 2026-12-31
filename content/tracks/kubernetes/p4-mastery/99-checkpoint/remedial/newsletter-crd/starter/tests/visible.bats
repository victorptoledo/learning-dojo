load /opt/dojo/k8s

@test "the status subresource is on" {
    run yq '.spec.versions[0].subresources | has("status")' "$BATS_TEST_DIRNAME/../crd/newsletters.yaml"
    assert_output "true"
}
