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
}

# commit_in DIR FILE TEXT SUBJECT - writes TEXT into FILE and commits it.
commit_in() {
    printf '%s\n' "$3" > "$1/$2"
    git -C "$1" add "$2"
    git -C "$1" commit -q -m "$4"
}

@test "accepts main and a well named branch" {
    git -C "$repo" switch -q -c feature/cart-2
    commit_in "$repo" cart.txt "cart" "Add cart"
    run git -C "$repo" push -q origin main feature/cart-2
    assert_success
    assert_output ""
}
