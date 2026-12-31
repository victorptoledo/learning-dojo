setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "closes a file that others can read" {
    mkdir "$BATS_TEST_TMPDIR/notes"
    touch "$BATS_TEST_TMPDIR/notes/diary.txt"
    chmod 644 "$BATS_TEST_TMPDIR/notes/diary.txt"
    run bash lock.sh "$BATS_TEST_TMPDIR/notes"
    assert_success
    assert_output "closed diary.txt"
    [ "$(stat -c %a "$BATS_TEST_TMPDIR/notes/diary.txt")" = 600 ]
}
