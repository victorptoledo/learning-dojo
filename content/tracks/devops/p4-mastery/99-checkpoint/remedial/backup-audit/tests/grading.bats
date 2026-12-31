load /opt/dojo/devops

audit() {
    printf '%s\n' "$@" > "$BATS_TEST_TMPDIR/list.txt"
    run bash audit.sh "$BATS_TEST_TMPDIR/list.txt"
}

@test "the limits themselves are fine" {
    audit 'a critical 15 30' 'b standard 1440 90'
    assert_success
    assert_output "audit: 2 services, 0 problems"
}

@test "one more than the limit is a problem, backup first" {
    audit 'a critical 16 31' 'b standard 1441 91'
    assert_equal "$status" 1
    assert_output "a: backup is 16 minutes old, limit 15
a: restore test is 31 days old, limit 30
b: backup is 1441 minutes old, limit 1440
b: restore test is 91 days old, limit 90
audit: 2 services, 4 problems"
}

@test "a restore that was never tested is a problem" {
    audit 'a critical 1 never'
    assert_equal "$status" 1
    assert_output "a: never tested a restore
audit: 1 services, 1 problems"
}

@test "an unknown tier is reported and the audit goes on" {
    audit 'a gold 1 1' 'b critical 99 1'
    assert_equal "$status" 1
    assert_output "a: unknown tier 'gold'
b: backup is 99 minutes old, limit 15
audit: 2 services, 2 problems"
}

@test "comments and empty lines are not services" {
    audit '# a critical 99 99' '' 'b   critical   1   1'
    assert_success
    assert_output "audit: 1 services, 0 problems"
}

@test "without a file it prints the usage and exits 2" {
    run --separate-stderr bash audit.sh
    assert_equal "$status" 2
    assert_output ""
    assert_equal "$stderr" "usage: audit.sh BACKUPS"
}
