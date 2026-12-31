load /opt/dojo/facts

@test "prints its version" {
    run cmd_out default
    assert_output "stamp 2.5.0"
}
