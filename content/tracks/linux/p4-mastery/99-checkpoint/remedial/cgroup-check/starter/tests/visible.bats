setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "reports a service that was killed" {
    mkdir "$BATS_TEST_TMPDIR/shop.service"
    printf 'low 0\nhigh 0\nmax 57\noom 3\noom_kill 2\n' > "$BATS_TEST_TMPDIR/shop.service/memory.events"
    run bash limits.sh "$BATS_TEST_TMPDIR/shop.service"
    assert_failure 1
    assert_output "shop.service: killed 2 times for memory"
}
