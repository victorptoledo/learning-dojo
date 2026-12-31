setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "repeats a drink and its size" {
    run bash order.sh tea large
    assert_success
    assert_output "1 large tea"
}
