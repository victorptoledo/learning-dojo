load /opt/dojo/facts

@test "the container keeps running" {
    run container_status
    assert_output "running"
}
