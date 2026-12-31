setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "counts to the end" {
    TICK=0.05 run bash timer.sh 3 "$BATS_TEST_TMPDIR/state"
    assert_success
    assert_output "tick 1
tick 2
tick 3
tea is ready"
    [ ! -e "$BATS_TEST_TMPDIR/state" ]
}
