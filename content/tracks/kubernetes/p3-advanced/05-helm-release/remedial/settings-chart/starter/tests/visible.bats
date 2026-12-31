load /opt/dojo/k8s

@test "the default settings are in the ConfigMap, as strings" {
    run get default ConfigMap portal '.data | tojson'
    assert_output '{"PAGE_SIZE":"30","SHOW_PRICES":"true","THEME":"light"}'
}
