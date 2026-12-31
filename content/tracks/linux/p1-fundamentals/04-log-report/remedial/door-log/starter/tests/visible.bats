setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "summarises the sample" {
    run bash doors.sh sample.log
    assert_success
    assert_output "people: 2
first: 08:01
busiest: front 2"
}
