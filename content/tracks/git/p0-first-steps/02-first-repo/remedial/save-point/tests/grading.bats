setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    repo="$BATS_TEST_TMPDIR/my notes"
    git init -q "$repo"
    echo "*.tmp" > "$repo/.gitignore"
    echo milk > "$repo/list.txt"
    echo old > "$repo/old.txt"
    git -C "$repo" add -A
    git -C "$repo" commit -q -m "Start"
}

@test "commits new, edited and deleted files together" {
    echo bread >> "$repo/list.txt"
    rm "$repo/old.txt"
    mkdir "$repo/sub"
    echo new > "$repo/sub/new.txt"
    run bash save.sh "$repo" "Tidy up"
    assert_success
    assert_output "saved: Tidy up"
    [ -z "$(git -C "$repo" status --porcelain)" ]
    [ "$(git -C "$repo" ls-files | tr '\n' ' ')" = ".gitignore list.txt sub/new.txt " ]
}

@test "the message has a default" {
    echo bread >> "$repo/list.txt"
    run bash save.sh "$repo"
    assert_output "saved: Save point"
    [ "$(git -C "$repo" log -1 --format=%s)" = "Save point" ]
}

@test "without changes there is no commit" {
    echo x > "$repo/a.tmp"
    run bash save.sh "$repo" "Nothing"
    assert_success
    assert_output "nothing to save"
    [ "$(git -C "$repo" rev-list --count HEAD)" = 1 ]
}

@test "reports wrong use on stderr" {
    run --separate-stderr bash save.sh
    assert_failure 2
    [ "$stderr" = "usage: save.sh REPO [MESSAGE]" ]
    mkdir "$BATS_TEST_TMPDIR/plain"
    run --separate-stderr bash save.sh "$BATS_TEST_TMPDIR/plain"
    assert_failure 1
    assert_output ""
    [ "$stderr" = "save.sh: not a git repository: $BATS_TEST_TMPDIR/plain" ]
}
