load /opt/dojo/facts

@test "converts one kilometre by default" {
    run cmd_out default
    assert_output "1 km = 0.6 mi"
}
