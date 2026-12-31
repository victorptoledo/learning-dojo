load /opt/dojo/facts

@test "the radio is process 1 and plays" {
    run container_logs
    assert_output "radio: pid 1 plays jazz at 5"
}
