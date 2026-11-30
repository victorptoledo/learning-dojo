setup() {
    source "$BATS_TEST_DIRNAME/helpers.sh"
}

@test "a clean commit goes through and each staged file is scanned by name" {
    put app.py "print('hi')\n"
    put docs/guide.md "hello\n"
    git -C "$repo" add -A
    run commit
    assert_success
    [ "$(commits)" -eq 1 ] || fail "the commit was not made"
    run grep -c '^call scan --stdin-name ' "$SECRETSCAN_LOG"
    assert_output "2"
    run grep -F 'call scan --stdin-name docs/guide.md' "$SECRETSCAN_LOG"
    assert_success
}

@test "a staged secret blocks the commit and says where it is" {
    baseline
    put config.py "region = 1\nkey = '$KEY'\n"
    git -C "$repo" add config.py
    run commit
    assert_failure
    assert_output --partial "config.py:2:aws-access-key-id:AKIA***"
    assert_output --partial "commit blocked"
    [ "$(commits)" -eq 1 ] || fail "the commit was made anyway"
}

@test "the staged version is scanned, not the file on disk" {
    baseline
    put config.py "key = '$KEY'\n"
    git -C "$repo" add config.py
    put config.py "key = 'from the environment'\n"
    run commit
    assert_failure
    [ "$(commits)" -eq 1 ] || fail "a secret still in the index was committed"
}

@test "a secret only on disk does not block a clean staged version" {
    baseline
    put config.py "key = 'from the environment'\n"
    git -C "$repo" add config.py
    put config.py "key = '$KEY'\n"
    run commit
    assert_success
    run grep -F "content config.py: key = 'from the environment'" "$SECRETSCAN_LOG"
    assert_success
}

@test "every file is scanned, and every finding is shown" {
    baseline
    put a.env "$KEY\n"
    put b.env "ok\n$KEY\n"
    put c.txt "fine\n"
    git -C "$repo" add -A
    run commit
    assert_failure
    assert_output --partial "a.env:1:aws-access-key-id"
    assert_output --partial "b.env:2:aws-access-key-id"
    run grep -c '^call ' "$SECRETSCAN_LOG"
    assert_output "3"
}

@test "names with spaces and accents arrive whole" {
    baseline
    put "my notes/café menu.txt" "$KEY\n"
    git -C "$repo" add -A
    run commit
    assert_failure
    assert_output --partial "my notes/café menu.txt:1:aws-access-key-id"
}

@test "deleted files are not scanned" {
    put old.txt "old\n"
    git -C "$repo" add -A
    git -C "$repo" commit -q --no-verify -m "old"
    : > "$SECRETSCAN_LOG"
    git -C "$repo" rm -q old.txt
    run commit "remove old"
    assert_success
    run grep -c 'old.txt' "$SECRETSCAN_LOG"
    assert_output "0"
}

@test "a commit with nothing staged does not call the scanner" {
    baseline
    run git -C "$repo" commit -q --allow-empty -m "empty"
    assert_success
    [ ! -s "$SECRETSCAN_LOG" ] || fail "the scanner was called: $(cat "$SECRETSCAN_LOG")"
}

@test "a scanner that fails blocks the commit" {
    baseline
    put broken.txt "FAILSCAN\n"
    git -C "$repo" add -A
    run commit
    assert_failure
    assert_output --partial "broken.txt"
    [ "$(commits)" -eq 1 ] || fail "the commit was made although the scan failed"
}

@test "a missing scanner blocks the commit instead of letting it through" {
    baseline
    rm "$BATS_TEST_TMPDIR/bin/secretscan"
    put app.py "x = 1\n"
    git -C "$repo" add -A
    PATH="$BATS_TEST_TMPDIR/bin:/usr/bin:/bin" run commit
    assert_failure
    [ "$(commits)" -eq 1 ] || fail "the commit was made with no scanner"
}

@test "a renamed file is scanned under its new name" {
    put old.txt "fine\n"
    git -C "$repo" add -A
    git -C "$repo" commit -q --no-verify -m "old"
    : > "$SECRETSCAN_LOG"
    git -C "$repo" mv old.txt new.txt
    run commit "rename"
    assert_success
    run grep -F 'call scan --stdin-name new.txt' "$SECRETSCAN_LOG"
    assert_success
}
