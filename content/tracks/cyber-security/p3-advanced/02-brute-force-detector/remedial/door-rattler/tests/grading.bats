setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    LOG="$BATS_TEST_TMPDIR/web.log"
    : >"$LOG"
}

line() { # address path status [rest]
    printf '%s - - [14/Nov/2030:10:00:00 +0000] "GET %s HTTP/1.1" %s 10 "-" "%s"\n' "$1" "$2" "$3" "${4:-x}" >>"$LOG"
}

@test "a higher number silences the sample" {
    run bash rattle.sh sample.log 7
    assert_success
    assert_output ""
}

@test "the same path again is not a new path" {
    for _ in 1 2 3 4 5 6; do line 10.0.0.1 /a 404; done
    line 10.0.0.1 "/a?x=1" 404
    run bash rattle.sh "$LOG" 2
    assert_success
    run bash rattle.sh "$LOG" 1
    assert_failure 1
    assert_output "10.0.0.1 1 7"
}

@test "most paths first, then by address" {
    for path in /a /b; do line 10.0.0.9 $path 404; line 10.0.0.10 $path 404; line 9.9.9.9 $path 404; done
    line 9.9.9.9 /c 404
    run bash rattle.sh "$LOG" 2
    assert_output "9.9.9.9 3 3
10.0.0.10 2 2
10.0.0.9 2 2"
}

@test "only 404 counts and only open doors are found" {
    line 1.1.1.1 /a 404
    line 1.1.1.1 /b 403
    line 1.1.1.1 /c 200
    line 1.1.1.1 /admin/users 200
    line 1.1.1.1 /.env 200
    line 2.2.2.2 /a 404
    line 2.2.2.2 /admin 403
    line 2.2.2.2 /my/admin 200
    line 3.3.3.3 /.env 200
    run bash rattle.sh "$LOG" 1
    assert_output "1.1.1.1 1 1 FOUND /admin/users
2.2.2.2 1 1"
}

@test "strangers cannot write the status" {
    line 1.1.1.1 /a 200 'bot" 404 10 "'
    line 1.1.1.1 /b 200 'GET /x HTTP/1.1" 404'
    echo '1.1.1.1 - - [14/Nov/2030:10:00:00 +0000] "-" 404 0 "-" "-"' >>"$LOG"
    echo '1.1.1.1 - - [14/Nov/2030:10:00:00 +0000] "" 404 0 "-" "-"' >>"$LOG"
    run bash rattle.sh "$LOG" 1
    assert_success
    assert_output ""
}

@test "a strange path is not printed" {
    line 1.1.1.1 /a 404
    line 1.1.1.1 "/.x;\$(reboot)" 200
    run bash rattle.sh "$LOG" 1
    assert_output "1.1.1.1 1 1 FOUND (strange path)"
}

@test "wrong arguments end with 2" {
    run bash rattle.sh /no/such/file
    assert_failure 2
    run bash rattle.sh
    assert_failure 2
    for min in 0 -1 five ""; do
        [ -n "$min" ] || continue
        run bash rattle.sh sample.log "$min"
        assert_failure 2
    done
    run bash rattle.sh "$LOG"
    assert_success
}
