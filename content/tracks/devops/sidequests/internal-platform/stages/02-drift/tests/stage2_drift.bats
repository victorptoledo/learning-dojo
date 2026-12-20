setup() {
    source "$BATS_TEST_DIRNAME/helpers.sh"
    live="$BATS_TEST_TMPDIR/live.json"
    platform config render orders production > "$live"
}

# edit FILTER: changes the live configuration with a jq filter.
edit() {
    jq "$1" "$live" > "$live.new"
    mv "$live.new" "$live"
}

@test "drift: none when the live configuration is the rendered one" {
    run platform drift orders production "$live"
    assert_success
    assert_output "orders production: no drift"
}

@test "drift: a real secret value where the reference is, is not drift, and is never printed" {
    edit '.database.password = "s3cr3t-value"'
    run platform drift orders production "$live"
    assert_success
    assert_output "orders production: no drift"
}

@test "drift: changed, missing and unexpected keys, sorted by key" {
    edit '.service.replicas = 4 | del(.log.format) | .service.debug = true | .database.password = "s3cr3t-value"'
    run platform drift orders production "$live"
    assert_failure 1
    assert_output "$(printf '%s\n' \
        'missing log.format (want "json")' \
        'unexpected service.debug' \
        'changed service.replicas: 6 -> 4' \
        'orders production: 3 drifted')"
    refute_output --partial "s3cr3t"
}

@test "drift: a missing secret says so without a value, an empty one is a change" {
    edit 'del(.database.password)'
    run platform drift orders production "$live"
    assert_failure 1
    assert_line --index 0 "missing database.password"
    edit '.database.password = ""'
    run platform drift orders production "$live"
    assert_failure 1
    assert_line --index 0 'changed database.password: "${secret:orders-db-password}" -> ""'
}

@test "drift: keys the system manages are ignored, by prefix, as drift-ignore.txt says" {
    edit '.status.ready = true | .metadata.generation = 7 | .statuspage = "x"'
    run platform drift orders production "$live"
    assert_failure 1
    assert_output "$(printf '%s\n' 'unexpected statuspage' 'orders production: 1 drifted')"
    rm "$repo/config/drift-ignore.txt"
    run platform drift orders production "$live"
    assert_failure 1
    assert_line --index 3 "orders production: 3 drifted"
}

@test "drift: bad input exits 2" {
    run platform drift orders production "$BATS_TEST_TMPDIR/none.json"
    assert_failure 2
    echo '[1, 2]' > "$live"
    run platform drift orders production "$live"
    assert_failure 2
    echo 'not json' > "$live"
    run platform drift orders production "$live"
    assert_failure 2
    run platform drift billing production "$live"
    assert_failure 2
}
