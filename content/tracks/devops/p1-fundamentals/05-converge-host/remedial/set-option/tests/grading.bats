bats_load_library bats-support
bats_load_library bats-assert

setup() { file=$BATS_TEST_TMPDIR/app.conf; }

@test "the second run changes nothing, not even the file's time" {
    run bash set-option.sh "$file" PORT 8080
    assert_output "changed: PORT"
    touch -d '2020-01-01 00:00:00 UTC' "$file"
    run bash set-option.sh "$file" PORT 8080
    assert_success
    assert_output "ok: PORT"
    run stat -c %Y "$file"
    assert_output "1577836800"
}

@test "adds a missing key at the end" {
    printf '%s\n' 'HOST=web' > "$file"
    run bash set-option.sh "$file" PORT 80
    assert_output "changed: PORT"
    run cat "$file"
    assert_output $'HOST=web\nPORT=80'
}

@test "keeps one line when the key is repeated" {
    printf '%s\n' 'PORT=80' 'HOST=web' 'PORT=80' 'PORT=81' > "$file"
    run bash set-option.sh "$file" PORT 80
    assert_output "changed: PORT"
    run cat "$file"
    assert_output $'PORT=80\nHOST=web'
}

@test "similar keys and comments are left alone" {
    printf '%s\n' '#PORT=1' 'EXPORT=2' 'PORT_ADMIN=3' '' '  PORT=4' > "$file"
    run bash set-option.sh "$file" PORT 80
    run cat "$file"
    assert_output $'#PORT=1\nEXPORT=2\nPORT_ADMIN=3\n\n  PORT=4\nPORT=80'
}

@test "the value may hold slashes, ampersands and spaces" {
    printf '%s\n' 'URL=old' > "$file"
    bash set-option.sh "$file" URL 'http://web/a?b=1&c=*  d'
    run cat "$file"
    assert_output 'URL=http://web/a?b=1&c=*  d'
}

@test "wrong arguments print the usage and exit 2" {
    run --separate-stderr bash set-option.sh "$file" PORT
    assert_equal "$status" 2
    assert_output ""
    assert_equal "$stderr" "usage: set-option.sh FILE KEY VALUE"
}
