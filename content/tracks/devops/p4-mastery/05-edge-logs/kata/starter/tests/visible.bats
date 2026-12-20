setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    export TRUSTED_PROXIES="10.0.0.5 10.0.0.6"
}

@test "the sample log parses into three objects" {
    run bash parse.sh access.log
    assert_success
    [ "$(printf '%s\n' "$output" | wc -l)" -eq 3 ]
    assert_line --index 0 --partial '"path":"/api/orders"'
}

@test "the report counts the sample" {
    run bash -c 'bash parse.sh access.log | bash report.sh'
    assert_line "requests 3"
}
