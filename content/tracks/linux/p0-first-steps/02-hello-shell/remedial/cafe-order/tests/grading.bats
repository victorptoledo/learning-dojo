setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "a missing size is medium" {
    run bash order.sh tea
    assert_success
    assert_output "1 medium tea"
}

@test "a missing or empty drink is coffee" {
    run bash order.sh
    assert_success
    assert_output "1 medium coffee"
    run bash order.sh "" small
    assert_output "1 small coffee"
}

@test "a drink of two words stays one drink" {
    run bash order.sh "green  tea" small milk
    assert_success
    assert_output "1 small green  tea with 1 extra"
}

@test "counts extras, not words" {
    run bash order.sh tea large milk "2 sugars"
    assert_success
    assert_output "1 large tea with 2 extras"
}
