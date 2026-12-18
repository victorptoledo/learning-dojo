load /opt/dojo/devops

@test "the playbook targets the web group" {
    run yaml site.yml '.[0].hosts'
    assert_output "web"
}

@test "the module declares the hostname output" {
    run tf_outputs .
    assert_line "hostname"
}
