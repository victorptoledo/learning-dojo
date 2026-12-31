setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

# service NAME CURRENT MAX OOM_KILL PERIODS THROTTLED
service() {
    dir="$BATS_TEST_TMPDIR/$1"
    mkdir -p "$dir"
    echo "$2" > "$dir/memory.current"
    echo "$3" > "$dir/memory.max"
    printf 'low 0\nhigh 0\nmax 9\noom 5\noom_kill %s\noom_group_kill 0\n' "$4" > "$dir/memory.events"
    printf 'usage_usec 9000\nuser_usec 8000\nnr_periods %s\nnr_throttled %s\nthrottled_usec 777\n' "$5" "$6" \
        > "$dir/cpu.stat"
}

@test "oom alone is not a kill" {
    service api 10 1000 0 0 0
    run bash limits.sh "$dir"
    assert_success
    assert_output "api: ok"
}

@test "memory near its limit, rounded down" {
    service full 909 1000 0 0 0
    run bash limits.sh "$dir"
    assert_failure 1
    assert_output "full: memory at 90% of its limit"
    service almost 899 1000 0 0 0
    run bash limits.sh "$dir"
    assert_success
}

@test "no memory limit and no CPU quota" {
    service free 99999999 max 0 0 0
    run bash limits.sh "$dir"
    assert_success
    assert_output "free: ok"
}

@test "throttling counts periods" {
    service slow 1 max 0 1000 400
    run bash limits.sh "$dir"
    assert_failure 1
    assert_output "slow: throttled in 40% of its periods"
    service fine 1 max 0 1000 249
    run bash limits.sh "$dir"
    assert_success
}

@test "only the first problem of each service, in the order given" {
    service zed 999 1000 1 10 10
    zed=$dir
    service "my app" 950 1000 0 10 10
    app=$dir
    service calm 1 1000 0 10 0
    run bash limits.sh "$zed" "$app/" "$dir"
    assert_failure 1
    assert_output "zed: killed 1 times for memory
my app: memory at 95% of its limit
calm: ok"
}

@test "missing files skip their checks" {
    mkdir "$BATS_TEST_TMPDIR/bare"
    run bash limits.sh "$BATS_TEST_TMPDIR/bare"
    assert_success
    assert_output "bare: ok"
}

@test "checks its arguments before it prints" {
    service api 10 1000 0 0 0
    run --separate-stderr bash limits.sh "$dir" "$BATS_TEST_TMPDIR/none"
    assert_failure 2
    assert_output ""
    [ "$stderr" = "usage: limits.sh DIR..." ]
    run bash limits.sh
    assert_failure 2
}
