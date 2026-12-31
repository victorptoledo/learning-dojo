setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    server="$BATS_TEST_TMPDIR/server.git"
    repo="$BATS_TEST_TMPDIR/me"
    git init -q --bare "$server"
    cp rules.sh "$server/hooks/pre-receive"
    chmod +x "$server/hooks/pre-receive"
    git init -q "$repo"
    git -C "$repo" remote add origin "$server"
    commit_in "$repo" README.md "# Shop" "Start"
    git -C "$repo" push -q origin main
}

# commit_in DIR FILE TEXT SUBJECT - writes TEXT into FILE and commits it.
commit_in() {
    printf '%s\n' "$3" > "$1/$2"
    git -C "$1" add "$2"
    git -C "$1" commit -q -m "$4"
}

on_server() { git -C "$server" for-each-ref --format='%(refname:lstrip=1)' | tr '\n' ' '; }
big() { head -c "$1" /dev/zero > "$repo/$2"; git -C "$repo" add -A; git -C "$repo" commit -q -m "Add $2"; }

@test "refuses badly named branches, and the whole push with them" {
    git -C "$repo" branch fix/ok
    for name in cart feature/Cart feature/a/b feature main2; do git -C "$repo" branch "$name" 2> /dev/null || true; done
    run git -C "$repo" push origin fix/ok cart feature/Cart feature/a/b main2
    assert_failure
    assert_output --partial "rules: bad branch name: cart"
    assert_output --partial "rules: bad branch name: feature/Cart"
    assert_output --partial "rules: bad branch name: feature/a/b"
    assert_output --partial "rules: bad branch name: main2"
    refute_output --partial "name: fix/ok"
    [ "$(on_server)" = "heads/main " ]
}

@test "main cannot be deleted and an old branch can" {
    git -C "$server" config receive.denyDeleteCurrent ignore
    git -C "$server" branch Old main
    run git -C "$repo" push -q origin :Old
    assert_success
    run git -C "$repo" push origin :main
    assert_failure
    assert_output --partial "rules: main cannot be deleted"
    [ "$(on_server)" = "heads/main " ]
}

@test "refuses a big file, with spaces in its name" {
    big 100001 "big photo.png"
    run git -C "$repo" push origin main
    assert_failure
    assert_output --partial "rules: too big: big photo.png"
}

@test "exactly 100000 bytes is fine" {
    big 100000 photo.png
    run git -C "$repo" push -q origin main
    assert_success
}

@test "a big file that a later commit removes still counts" {
    big 100001 dump.sql
    git -C "$repo" rm -q dump.sql
    git -C "$repo" commit -q -m "Remove the dump"
    run git -C "$repo" push origin main
    assert_failure
    assert_output --partial "rules: too big: dump.sql"
}

@test "what the server has already is not checked again" {
    mv "$server/hooks/pre-receive" "$BATS_TEST_TMPDIR/hook"
    big 100001 old.bin
    git -C "$repo" push -q origin main
    mv "$BATS_TEST_TMPDIR/hook" "$server/hooks/pre-receive"
    commit_in "$repo" a.txt "a" "Add a"
    run git -C "$repo" push -q origin main
    assert_success
}

@test "tags have free names but no big files" {
    git -C "$repo" tag Any.Name
    run git -C "$repo" push -q origin Any.Name
    assert_success
    git -C "$repo" switch -q --detach
    big 100001 huge.bin
    git -C "$repo" tag huge
    run git -C "$repo" push origin huge
    assert_failure
    assert_output --partial "rules: too big: huge.bin"
}
