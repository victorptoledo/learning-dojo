setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
}

@test "tells the story of a file" {
    repo="$BATS_TEST_TMPDIR/shop"
    git init -q "$repo"
    echo 1 > "$repo/cart.sh"
    git -C "$repo" add .
    GIT_AUTHOR_DATE="2026-11-02T10:00:00Z" git -C "$repo" commit -q -m "Add cart"
    run bash touched.sh "$repo" cart.sh
    assert_success
    assert_output "2026-11-02 Dojo Tester: Add cart
commits: 1
people: 1"
}
