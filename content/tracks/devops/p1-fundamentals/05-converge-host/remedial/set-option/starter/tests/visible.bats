bats_load_library bats-support
bats_load_library bats-assert

@test "replaces a value in its place" {
    file=$BATS_TEST_TMPDIR/app.conf
    printf '%s\n' '# app' 'PORT=80' 'HOST=web' > "$file"
    run bash set-option.sh "$file" PORT 8080
    assert_success
    assert_output "changed: PORT"
    run cat "$file"
    assert_output $'# app\nPORT=8080\nHOST=web'
}
