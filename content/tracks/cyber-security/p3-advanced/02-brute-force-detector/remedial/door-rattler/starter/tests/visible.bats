setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "finds the scanner in the sample" {
    run bash rattle.sh sample.log
    assert_failure 1
    assert_output "203.0.113.9 6 7 FOUND /.git/config"
}
