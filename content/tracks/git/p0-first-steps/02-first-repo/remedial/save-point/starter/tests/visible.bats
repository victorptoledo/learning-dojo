setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    repo="$BATS_TEST_TMPDIR/notes"
    git init -q "$repo"
}

@test "commits a new file" {
    echo milk > "$repo/list.txt"
    run bash save.sh "$repo" "Add shopping list"
    assert_success
    assert_output "saved: Add shopping list"
    [ "$(git -C "$repo" log --format=%s)" = "Add shopping list" ]
}
