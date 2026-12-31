setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    hook="$PWD/pre-commit.sh"
    repo="$BATS_TEST_TMPDIR/shop"
    git init -q "$repo"
    cd "$repo"
}

@test "refuses a debugging line" {
    printf 'one\n  debugger;\n' > cart.js
    git add cart.js
    run --separate-stderr bash "$hook"
    assert_failure 1
    assert_output ""
    [ "$stderr" = "cart.js:2: debugger;
pre-commit: remove the lines above, or use --no-verify" ]
}
