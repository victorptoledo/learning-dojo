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
    git -C "$repo" switch -q -c fix
    commit_in "$repo" fix.txt "fix" "Fix a typo"
}

# commit_in DIR FILE TEXT SUBJECT - writes TEXT into FILE and commits it.
commit_in() {
    printf '%s\n' "$3" > "$1/$2"
    git -C "$1" add "$2"
    git -C "$1" commit -q -m "$4"
}

@test "pushed work is ready for a pull request" {
    git -C "$repo" push -q origin fix
    run bash status.sh "$repo" fix
    assert_success
    assert_output "your work: 1 commits
upstream moved: 0 commits
not pushed: 0 commits
next: open a pull request"
}

@test "upstream moved and one commit is not pushed" {
    git -C "$repo" push -q origin fix
    commit_in "$repo" more.txt "more" "Fix another"
    commit_in "$project" a.txt "a" "Add a"
    commit_in "$project" b.txt "b" "Add b"
    git -C "$repo" fetch -q upstream
    run bash status.sh "$repo" fix
    assert_output "your work: 2 commits
upstream moved: 2 commits
not pushed: 1 commits
next: rebase"
}

@test "does not fetch" {
    commit_in "$project" a.txt "a" "Add a"
    run bash status.sh "$repo" fix
    assert_line "upstream moved: 0 commits"
    assert_line "next: push"
}

@test "merged work can go" {
    git -C "$project" pull -q --ff-only "$repo" fix
    commit_in "$project" a.txt "a" "Add a"
    git -C "$repo" fetch -q upstream
    run bash status.sh "$repo" fix
    assert_output "your work: 0 commits
upstream moved: 1 commits
not pushed: 0 commits
next: delete"
}

@test "looks at the branch and not at HEAD" {
    git -C "$repo" switch -q main
    run bash status.sh "$repo" fix
    assert_line "your work: 1 commits"
}

@test "reports what is missing" {
    run --separate-stderr bash status.sh "$repo" nope
    assert_failure 1
    [ "$stderr" = "status.sh: no branch nope" ]
    git -C "$repo" remote remove upstream
    run --separate-stderr bash status.sh "$repo" fix
    assert_failure 1
    [ "$stderr" = "status.sh: no upstream/main, add the remote and fetch" ]
    run --separate-stderr bash status.sh "$repo"
    assert_failure 2
    [ "$stderr" = "usage: status.sh REPO BRANCH" ]
}
