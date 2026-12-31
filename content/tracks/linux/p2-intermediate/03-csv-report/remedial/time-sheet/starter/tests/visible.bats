setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "adds the hours of each person" {
    run bash hours.sh sheet.txt
    assert_success
    assert_output "ada 2.00
bruno 0.75
total 2.75"
}
