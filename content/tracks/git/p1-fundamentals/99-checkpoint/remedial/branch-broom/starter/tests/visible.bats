setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
}

@test "deletes a branch that is merged" {
    repo="$BATS_TEST_TMPDIR/shop"
    git init -q "$repo"
    git -C "$repo" commit -q --allow-empty -m "Start"
    git -C "$repo" branch docs
    run bash broom.sh "$repo"
    assert_success
    assert_output "deleted docs"
    [ "$(git -C "$repo" for-each-ref --format='%(refname)' refs/heads)" = "refs/heads/main" ]
}
