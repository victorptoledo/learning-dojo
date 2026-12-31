setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "switches to a new file" {
    cd "$BATS_TEST_TMPDIR"
    echo "port=80" > new
    run bash "$BATS_TEST_DIRNAME/../switch.sh" new app.conf
    assert_success
    assert_output "switched"
    [ "$(cat app.conf)" = "port=80" ]
}
