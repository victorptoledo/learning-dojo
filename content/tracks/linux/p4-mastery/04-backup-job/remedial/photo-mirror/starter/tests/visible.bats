setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "copies a new photo" {
    mkdir "$BATS_TEST_TMPDIR/src"
    echo beach > "$BATS_TEST_TMPDIR/src/a.jpg"
    run bash mirror.sh "$BATS_TEST_TMPDIR/src" "$BATS_TEST_TMPDIR/dest"
    assert_success
    assert_output "copied a.jpg
1 copied, 0 same, 0 conflicts"
    [ "$(cat "$BATS_TEST_TMPDIR/dest/a.jpg")" = beach ]
}
