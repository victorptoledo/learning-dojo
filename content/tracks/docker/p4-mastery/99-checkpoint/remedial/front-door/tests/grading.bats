load /opt/dojo/facts

# entrypoint ENV... -- COMMAND...: runs the learner's script here, without the image.
entrypoint() {
    local settings=()
    while [ "$1" != -- ]; do
        settings+=("$1")
        shift
    done
    shift
    run --separate-stderr env -u STATION -u VOLUME_LEVEL "${settings[@]}" sh entrypoint.sh "$@"
}

@test "writes the settings and runs any command" {
    run cmd_out conf
    assert_output "station=jazz
volume=5"
}

@test "passes the arguments and the exit status on" {
    entrypoint STATION=jazz -- printf '<%s>' "one two" three
    assert_success
    assert_output "<one two><three>"
    entrypoint STATION=jazz -- sh -c 'exit 7'
    assert_failure 7
}

@test "takes the settings of each start" {
    entrypoint STATION="slow jazz" VOLUME_LEVEL=9 -- cat /tmp/radio.conf
    assert_success
    assert_output "station=slow jazz
volume=9"
}

@test "refuses to start without a station" {
    for setting in STATION= NOTHING=; do
        entrypoint "$setting" -- echo played
        assert_failure 64
        assert_output ""
        [ "$stderr" = "entrypoint: STATION is required" ]
    done
}

@test "hands over as the same process" {
    env STATION=jazz sh entrypoint.sh sh -c 'echo $$' > "$BATS_TEST_TMPDIR/child" &
    pid=$!
    wait "$pid"
    [ "$(cat "$BATS_TEST_TMPDIR/child")" = "$pid" ] || fail "the command runs as a child: use exec"
}

@test "two replicas without a fixed port" {
    run compose_jq '.services.radio.deploy.replicas'
    assert_output "2"
    run compose_jq '.services.radio.ports // [] | map("\(.published // ""):\(.target)") | join(",")'
    assert_output ":8000"
}

@test "updates carefully and stops gently" {
    run compose_jq '.services.radio.deploy.update_config | "\(.parallelism) \(.order) \(.failure_action)"'
    assert_output "1 start-first rollback"
    run compose_jq '.services.radio.stop_grace_period'
    assert_output "20s"
}
