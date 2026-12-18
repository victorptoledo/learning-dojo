setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    bats_load_library bats-file
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    git config --global advice.detachedHead false
    t=$BATS_TEST_TMPDIR
    # upstream: the original project; fork: your copy on the host; repo: your clone of the fork.
    git init -q --bare "$t/upstream.git"
    git clone -q "$t/upstream.git" "$t/maint" 2> /dev/null
    commit_in "$t/maint" README.md "hello" "Initial commit"
    git -C "$t/maint" push -q origin main
    git clone -q --bare "$t/upstream.git" "$t/fork.git"
    git clone -q "$t/fork.git" "$t/repo"
    git -C "$t/repo" remote add upstream "$t/upstream.git"
    git -C "$t/repo" fetch -q upstream
    repo="$t/repo"
}

# commit_in DIR FILE CONTENT SUBJECT
commit_in() {
    printf '%s\n' "$3" > "$1/$2"
    git -C "$1" add -A
    git -C "$1" commit -q -m "$4"
}

upstream_moves() {
    commit_in "$t/maint" "news.txt" "news $1" "Upstream change $1"
    git -C "$t/maint" push -q origin main
}

feature() {
    git -C "$repo" checkout -q -b "$1" main
    commit_in "$repo" "$2" "$3" "Add $2"
    git -C "$repo" push -q origin "$1"
    git -C "$repo" checkout -q main
}

@test "main is fast-forwarded to upstream and pushed to the fork" {
    upstream_moves 1
    upstream_moves 2
    run bash fork-sync.sh "$repo"
    assert_success
    [ "$(git -C "$repo" rev-parse main)" = "$(git -C "$t/upstream.git" rev-parse main)" ]
    [ "$(git -C "$t/fork.git" rev-parse main)" = "$(git -C "$t/upstream.git" rev-parse main)" ]
}

@test "the branch is rebased on the new main and force-pushed with a lease" {
    feature topic feature.txt "work"
    upstream_moves 1
    run bash fork-sync.sh "$repo" topic
    assert_success
    git -C "$repo" merge-base --is-ancestor upstream/main topic
    [ "$(git -C "$repo" rev-list --count main..topic)" -eq 1 ]
    [ "$(git -C "$repo" rev-list --merges --count main..topic)" -eq 0 ]
    [ "$(git -C "$t/fork.git" rev-parse topic)" = "$(git -C "$repo" rev-parse topic)" ]
}

@test "the repository is left on the branch it started on, with a clean tree" {
    feature topic feature.txt "work"
    git -C "$repo" checkout -q topic
    upstream_moves 1
    run bash fork-sync.sh "$repo" topic
    assert_success
    assert_equal "$(git -C "$repo" symbolic-ref --short HEAD)" "topic"
    assert_equal "$(git -C "$repo" status --porcelain)" ""
}

@test "a main with commits upstream does not have is refused with exit 2" {
    commit_in "$repo" local.txt "oops" "Local commit on main"
    upstream_moves 1
    before=$(git -C "$t/fork.git" rev-parse main)
    run bash fork-sync.sh "$repo"
    assert_failure 2
    assert_equal "$(git -C "$t/fork.git" rev-parse main)" "$before"
}

@test "a conflicting rebase is aborted with exit 3 and the branch is untouched" {
    git -C "$repo" checkout -q -b topic main
    commit_in "$repo" news.txt "my version" "Edit news"
    git -C "$repo" push -q origin topic
    git -C "$repo" checkout -q main
    before=$(git -C "$repo" rev-parse topic)
    upstream_moves 1
    run bash fork-sync.sh "$repo" topic
    assert_failure 3
    assert_equal "$(git -C "$repo" rev-parse topic)" "$before"
    assert_dir_not_exists "$repo/.git/rebase-merge"
    assert_dir_not_exists "$repo/.git/rebase-apply"
    assert_equal "$(git -C "$repo" symbolic-ref --short HEAD)" "main"
}

@test "a branch that is not on the fork yet is pushed there" {
    git -C "$repo" checkout -q -b fresh main
    commit_in "$repo" fresh.txt "new" "Add fresh"
    git -C "$repo" checkout -q main
    upstream_moves 1
    run bash fork-sync.sh "$repo" fresh
    assert_success
    [ "$(git -C "$t/fork.git" rev-parse fresh)" = "$(git -C "$repo" rev-parse fresh)" ]
}

@test "uncommitted changes or a missing upstream remote stop it with exit 1" {
    echo "draft" > "$repo/draft.txt"
    git -C "$repo" add draft.txt
    run bash fork-sync.sh "$repo"
    assert_failure 1
    git -C "$repo" reset -q --hard
    git -C "$repo" remote remove upstream
    run bash fork-sync.sh "$repo"
    assert_failure 1
}

@test "a clean, rebased branch is ready" {
    feature topic a.txt "a"
    git -C "$repo" checkout -q topic
    commit_in "$repo" b.txt "b" "Add b"
    git -C "$repo" checkout -q main
    run bash pr-ready.sh "$repo" topic
    assert_success
    assert_output "ready: 2 commits"
}

@test "a branch behind upstream is not ready" {
    feature topic a.txt "a"
    upstream_moves 1
    git -C "$repo" fetch -q upstream
    run bash pr-ready.sh "$repo" topic
    assert_failure 1
    assert_line "not rebased on upstream/main"
}

@test "merge commits, unsquashed fixups and long subjects are all reported" {
    feature topic a.txt "a"
    git -C "$repo" checkout -q topic
    git -C "$repo" checkout -q -b side
    commit_in "$repo" side.txt "s" "Side work"
    git -C "$repo" checkout -q topic
    git -C "$repo" merge -q --no-ff -m "Merge side" side
    merge=$(git -C "$repo" rev-parse --short HEAD)
    commit_in "$repo" a.txt "a2" "fixup! Add a.txt"
    fixup=$(git -C "$repo" rev-parse --short HEAD)
    commit_in "$repo" c.txt "c" "Add a very long subject line that goes on and on well past the seventy-two characters"
    long=$(git -C "$repo" rev-parse --short HEAD)
    run bash pr-ready.sh "$repo" topic
    assert_failure 1
    assert_line "merge commit $merge"
    assert_line "unsquashed fixup $fixup"
    assert_line "subject too long $long"
}

@test "a file over 1 MiB is reported and nothing to merge is not ready" {
    feature topic a.txt "a"
    git -C "$repo" checkout -q topic
    head -c 1048577 /dev/zero > "$repo/dump.bin"
    git -C "$repo" add dump.bin
    git -C "$repo" commit -q -m "Add dump"
    git -C "$repo" checkout -q main
    run bash pr-ready.sh "$repo" topic
    assert_failure 1
    assert_line "file too large dump.bin"
    git -C "$repo" branch -q empty upstream/main
    run bash pr-ready.sh "$repo" empty
    assert_failure 1
    assert_line "no commits"
}
