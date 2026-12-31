setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "a key that everybody can read" {
    dir="$BATS_TEST_TMPDIR/etc"
    mkdir "$dir"
    echo secret >"$dir/server.key"
    chmod 644 "$dir/server.key"
    run bash loose.sh "$dir"
    assert_failure 1
    assert_output "HIGH private-key server.key"
}
