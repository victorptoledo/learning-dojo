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
}

@test "the first release is v0.1.0" {
    git -C "$repo" commit -q --allow-empty -m "feat: start"
    run bash release.sh "$repo"
    assert_success
    assert_output "v0.1.0"
    [ "$(git -C "$repo" cat-file -t v0.1.0)" = tag ]
}
