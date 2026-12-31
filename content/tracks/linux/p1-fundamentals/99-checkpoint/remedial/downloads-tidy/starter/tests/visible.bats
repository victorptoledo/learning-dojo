setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "reports a folder with one file" {
    mkdir "$BATS_TEST_TMPDIR/downloads"
    echo hello > "$BATS_TEST_TMPDIR/downloads/Readme.txt"
    run bash tidy.sh "$BATS_TEST_TMPDIR/downloads"
    assert_success
    assert_output "files: 1
empty: 0
newest: Readme.txt
by first letter:
1 r"
}
