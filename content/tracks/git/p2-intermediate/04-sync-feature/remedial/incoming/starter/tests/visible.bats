setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    origin="$BATS_TEST_TMPDIR/origin.git"
    repo="$BATS_TEST_TMPDIR/me"
    other="$BATS_TEST_TMPDIR/colleague"
    git init -q --bare "$origin"
    git clone -q "$origin" "$other" 2> /dev/null
    commit_in "$other" README.md "# Shop" "Start"
    git -C "$other" push -q origin main
    git clone -q "$origin" "$repo"
}

# commit_in DIR FILE TEXT SUBJECT - writes TEXT into FILE and commits it.
commit_in() {
    printf '%s\n' "$3" > "$1/$2"
    git -C "$1" add "$2"
    git -C "$1" commit -q -m "$4"
}

@test "moves forward to the server" {
    commit_in "$other" cart.txt "cart" "Add cart"
    git -C "$other" push -q origin main
    run bash incoming.sh "$repo"
    assert_success
    assert_output "+ Add cart
moved forward by 1"
    [ "$(cat "$repo/cart.txt")" = cart ]
}
