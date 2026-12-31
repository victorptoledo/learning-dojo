setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    log="$BATS_TEST_TMPDIR/my log"
}

@test "finds the earliest time in any order" {
    printf '%s\n' "10:30 ada lab" "09:59 chen lab" "11:00 ada front" > "$log"
    run bash doors.sh "$log"
    assert_success
    assert_output "people: 2
first: 09:59
busiest: lab 2"
}

@test "equal doors go in alphabetical order" {
    printf '%s\n' "08:00 a roof" "08:01 b lab" "08:02 c roof" "08:03 d lab" > "$log"
    run bash doors.sh "$log"
    assert_success
    assert_line "busiest: lab 2"
}

@test "ten uses beat nine" {
    for i in 0 1 2 3 4 5 6 7 8; do echo "08:0$i p$i attic"; done > "$log"
    for i in 0 1 2 3 4 5 6 7 8 9; do echo "09:0$i p$i yard"; done >> "$log"
    run bash doors.sh "$log"
    assert_line "people: 10"
    assert_line "busiest: yard 10"
}

@test "a wrong number of arguments is a usage error on stderr" {
    run --separate-stderr bash doors.sh
    assert_failure 2
    assert_output ""
    [ "$stderr" = "usage: doors.sh FILE" ]
    run --separate-stderr bash doors.sh a b
    assert_failure 2
}

@test "a missing file is an error on stderr" {
    run --separate-stderr bash doors.sh "$BATS_TEST_TMPDIR/no such"
    assert_failure 1
    assert_output ""
    [ "$stderr" = "doors.sh: cannot read $BATS_TEST_TMPDIR/no such" ]
}
