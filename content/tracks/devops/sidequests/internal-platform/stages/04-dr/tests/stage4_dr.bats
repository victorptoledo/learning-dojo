setup() {
    source "$BATS_TEST_DIRNAME/helpers.sh"
    source "$BATS_TEST_DIRNAME/backups.sh"
}

# healthy: both services within their policy.
healthy() {
    backup orders orders-1150.tar.gz 2026-03-10T11:50:00Z eu-west-1 us-east-1:immutable
    restored orders 2026-03-01T09:00:00Z true 600
    backup search search-0000.tar.gz 2026-03-10T00:00:00Z eu-west-1 eu-central-1:immutable
    restored search 2026-01-15T09:00:00Z true 100
}

@test "dr status: every service, in name order, within its production policy" {
    healthy
    run platform dr status "$backups"
    assert_success
    assert_output "$(printf '%s\n' 'orders: ok' 'search: ok')"
}

@test "dr status: too old, no copy elsewhere, nothing immutable, never tested" {
    backup orders orders-1130.tar.gz 2026-03-10T11:30:00Z eu-west-1
    backup orders orders-0900.tar.gz 2026-03-10T09:00:00Z eu-west-1 us-east-1:immutable
    restored orders 2026-01-01T09:00:00Z true 600
    run platform dr status "$backups"
    assert_failure 1
    assert_output "$(printf '%s\n' 'orders: rpo, no-copy, mutable, untested' 'search: rpo, no-copy, mutable, untested')"
}

@test "dr status: a restore slower than the RTO, and a failed test that does not count" {
    healthy
    restored orders 2026-03-05T09:00:00Z true 9000
    restored search 2026-03-09T09:00:00Z false 50
    run platform dr status "$backups"
    assert_failure 1
    assert_output "$(printf '%s\n' 'orders: rto' 'search: ok')"
    echo '[]' > "$backups/restores.json"
    restored search 2025-12-01T09:00:00Z true 50
    restored search 2026-03-09T09:00:00Z false 50
    run platform dr status "$backups"
    assert_line --index 1 "search: untested"
}

@test "dr drill: restores the newest backup of the primary region and records the test" {
    healthy
    backup orders orders-1155.tar.gz 2026-03-10T11:55:00Z us-east-1:immutable
    run --separate-stderr platform dr drill orders "$backups"
    assert_success
    assert_output --regexp '^drill orders: restored orders-1150\.tar\.gz in [0-9]+s$'
    assert_equal "$(jq -c '.[-1] | [.service, .file, .tested_at, .ok]' "$backups/restores.json")" \
        '["orders","orders-1150.tar.gz","2026-03-10T12:00:00Z",true]'
    assert_equal "$(jq length "$backups/restores.json")" 3
    assert_equal "$(jq -r '.[-1].seconds | type' "$backups/restores.json")" number
}

@test "dr drill: a backup that was never tested becomes tested" {
    backup search search-0000.tar.gz 2026-03-10T00:00:00Z eu-west-1 eu-central-1:immutable
    run platform dr status "$backups"
    assert_line --index 1 "search: untested"
    run platform dr drill search "$backups"
    assert_success
    run platform dr status "$backups"
    assert_line --index 1 "search: ok"
}

@test "dr drill: a corrupt, missing or empty backup fails, and the failure is recorded" {
    healthy
    printf 'flipped bits' >> "$backups/files/orders-1150.tar.gz"
    run --separate-stderr platform dr drill orders "$backups"
    assert_failure 1
    assert_equal "$stderr" "drill orders: FAILED, checksum mismatch"
    assert_equal "$(jq -c '.[-1] | [.file, .ok]' "$backups/restores.json")" '["orders-1150.tar.gz",false]'
    rm "$backups/files/orders-1150.tar.gz"
    run --separate-stderr platform dr drill orders "$backups"
    assert_failure 1
    assert_equal "$stderr" "drill orders: FAILED, the backup file is missing"
    printf 'not an archive' > "$backups/files/orders-1159.tar.gz"
    backup orders orders-1159.tar.gz 2026-03-10T11:59:00Z eu-west-1
    run --separate-stderr platform dr drill orders "$backups"
    assert_failure 1
    assert_equal "$stderr" "drill orders: FAILED, the archive does not extract"
    dump orders-1200.tar.gz ""
    backup orders orders-1200.tar.gz 2026-03-10T12:00:00Z eu-west-1
    run --separate-stderr platform dr drill orders "$backups"
    assert_failure 1
    assert_equal "$stderr" "drill orders: FAILED, no dump.sql in the backup"
    assert_equal "$(jq '[.[] | select(.ok | not)] | length' "$backups/restores.json")" 4
}

@test "dr: bad input exits 2" {
    backup orders orders-1150.tar.gz 2026-03-10T11:50:00Z us-east-1:immutable
    run platform dr drill orders "$backups"
    assert_failure 2
    assert_output --partial "no backup of orders in the primary region"
    run platform dr status "$BATS_TEST_TMPDIR/nowhere"
    assert_failure 2
    run platform dr drill billing "$backups"
    assert_failure 2
    run platform dr restore orders "$backups"
    assert_failure 2
}
