setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    script="$BATS_TEST_DIRNAME/../switch.sh"
    [ -f "$script" ] || script="$PWD/switch.sh"
    mkdir -p "$BATS_TEST_TMPDIR/etc" "$BATS_TEST_TMPDIR/in"
    cd "$BATS_TEST_TMPDIR"
    current="etc/app.conf"
    echo "port=80" > "$current"
    printf '# app\n\nport=8080\nlog_level2=a=b\nempty=\n' > in/new
}

@test "keeps the previous version and the new file" {
    run bash "$script" in/new "$current"
    assert_success
    assert_output "switched"
    cmp in/new "$current"
    [ "$(cat "$current.old")" = "port=80" ]
    [ "$(find etc -type f | wc -l)" -eq 2 ]
}

@test "reports the first bad line and changes nothing" {
    printf 'port=1\n\nPort=2\n=3\n' > "in/bad one"
    run --separate-stderr bash "$script" "in/bad one" "$current"
    assert_failure 1
    assert_output ""
    [ "$stderr" = "switch.sh: in/bad one:3: bad line" ]
    [ "$(cat "$current")" = "port=80" ]
    [ "$(ls -A etc)" = "app.conf" ]
}

@test "keys must start with a letter and have an equals sign" {
    for line in "9lives=1" "port 80" "my-key=1" " port=80"; do
        echo "$line" > in/bad
        run --separate-stderr bash "$script" in/bad "$current"
        assert_failure 1
        [ "$stderr" = "switch.sh: in/bad:1: bad line" ]
    done
}

@test "the same content is unchanged and keeps the old copy" {
    echo "port=79" > "$current.old"
    echo "port=80" > in/same
    run bash "$script" in/same "$current"
    assert_success
    assert_output "unchanged"
    [ "$(cat "$current.old")" = "port=79" ]
}

@test "swaps the file with a rename" {
    before=$(stat -c %i "$current")
    exec 5< "$current"
    run bash "$script" in/new "$current"
    assert_output "switched"
    [ "$(cat <&5)" = "port=80" ]
    [ "$(stat -c %i "$current")" != "$before" ]
}

@test "undoes the last switch once" {
    bash "$script" in/new "$current"
    run bash "$script" --undo "$current"
    assert_success
    assert_output "restored"
    [ "$(cat "$current")" = "port=80" ]
    run --separate-stderr bash "$script" --undo "$current"
    assert_failure 1
    [ "$stderr" = "switch.sh: nothing to undo" ]
}

@test "wrong use prints the usage" {
    run --separate-stderr bash "$script" in/new
    assert_failure 2
    [ "$stderr" = "usage: switch.sh NEW CURRENT | --undo CURRENT" ]
}
