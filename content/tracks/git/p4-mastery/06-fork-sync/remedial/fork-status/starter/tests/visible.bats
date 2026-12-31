setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    project="$BATS_TEST_TMPDIR/project"
    repo="$BATS_TEST_TMPDIR/me"
    git init -q "$project"
    commit_in "$project" README.md "# Shop" "Start"
    git clone -q --bare "$project" "$BATS_TEST_TMPDIR/fork.git"
    git clone -q "$BATS_TEST_TMPDIR/fork.git" "$repo"
    git -C "$repo" remote add upstream "$project"
    git -C "$repo" fetch -q upstream
}

# commit_in DIR FILE TEXT SUBJECT - writes TEXT into FILE and commits it.
commit_in() {
    printf '%s\n' "$3" > "$1/$2"
    git -C "$1" add "$2"
    git -C "$1" commit -q -m "$4"
}

@test "new work must be pushed" {
    git -C "$repo" switch -q -c fix
    commit_in "$repo" fix.txt "fix" "Fix a typo"
    run bash status.sh "$repo" fix
    assert_success
    assert_output "your work: 1 commits
upstream moved: 0 commits
not pushed: 1 commits
next: push"
}
