setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    script="$PWD/check.sh"
    cd "$BATS_TEST_TMPDIR"
}

@test "a small bundle is good" {
    printf '12345' > bundle.js
    run bash "$script" 5
    assert_success
    assert_output ""
}
