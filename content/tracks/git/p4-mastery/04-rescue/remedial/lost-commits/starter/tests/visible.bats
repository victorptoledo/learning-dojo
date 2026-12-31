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
    git -C "$repo" commit -q --allow-empty -m "Start"
}

@test "finds a commit after a reset" {
    git -C "$repo" commit -q --allow-empty -m "Add coupons"
    hash=$(git -C "$repo" rev-parse --short HEAD)
    git -C "$repo" reset -q --hard HEAD~1
    run bash lost.sh "$repo"
    assert_success
    assert_output "$hash Add coupons"
}
