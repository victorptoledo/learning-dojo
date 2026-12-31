load /opt/dojo/facts

@test "prints Monday's note" {
    run cmd_out default
    assert_output "Water the plants."
}
