setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    state="$BATS_TEST_TMPDIR/the state"
    out="$BATS_TEST_TMPDIR/out"
}

# Starts the timer in the background and waits until it has written its state file.
start() {
    TICK=$2 bash timer.sh "$1" "$state" > "$out" 2>&1 3>&- &
    pid=$!
    for _ in $(seq 50); do
        if [ -s "$state" ]; then return 0; fi
        sleep 0.1
    done
    return 1
}

@test "the state file holds the process id while it runs" {
    start 100 0.1
    [ "$(cat "$state")" = "$pid" ]
    kill "$pid"
    wait "$pid" || true
    [ ! -e "$state" ]
}

@test "SIGTERM cancels at once, also in a long tick" {
    start 3 30
    before=$SECONDS
    kill -TERM "$pid"
    status=0
    wait "$pid" || status=$?
    [ "$status" -eq 130 ]
    [ $((SECONDS - before)) -lt 10 ]
    [ "$(cat "$out")" = "cancelled" ]
    [ ! -e "$state" ]
}

@test "SIGUSR1 reports and the count goes on" {
    start 2 1.5
    kill -USR1 "$pid"
    wait "$pid"
    [ "$(cat "$out")" = "left: 2
tick 1
tick 2
tea is ready" ]
}

@test "SIGUSR1 does not shorten a tick" {
    start 1 2
    before=$(date +%s%N)
    sleep 0.3
    kill -USR1 "$pid"
    wait "$pid"
    grep -qx "tick 1" "$out"
    [ $(($(date +%s%N) - before)) -gt 1300000000 ]
}

@test "refuses bad arguments without a state file" {
    for ticks in 0 -1 two 1.5 ""; do
        run --separate-stderr bash timer.sh "$ticks" "$state"
        assert_failure 2
        [ "$stderr" = "usage: timer.sh TICKS STATE" ]
        [ ! -e "$state" ]
    done
    run bash timer.sh 3
    assert_failure 2
}
