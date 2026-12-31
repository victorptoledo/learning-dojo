setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    repo="$BATS_TEST_TMPDIR/shop"
    git init -q "$repo"
    commit_in "$repo" README.md "# Shop" "Start"
    git -C "$repo" switch -q -c cart
}

# commit_in DIR FILE TEXT SUBJECT - writes TEXT into FILE and commits it.
commit_in() {
    printf '%s\n' "$3" > "$1/$2"
    git -C "$1" add "$2"
    git -C "$1" commit -q -m "$4"
}

@test "puts the change into the right commit" {
    commit_in "$repo" cart.sh "add" "Add cart"
    commit_in "$repo" tax.sh "tax" "Add tax"
    echo "add and remove" > "$repo/cart.sh"
    run bash fixthat.sh "$repo" main cart.sh
    assert_success
    assert_output "fixed: Add cart"
    [ "$(git -C "$repo" log --format=%s main..HEAD | tr '\n' ',')" = "Add tax,Add cart," ]
    [ "$(git -C "$repo" show HEAD~1:cart.sh)" = "add and remove" ]
}
