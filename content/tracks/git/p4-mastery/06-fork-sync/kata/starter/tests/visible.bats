setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    bats_load_library bats-file
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    t=$BATS_TEST_TMPDIR
    git init -q --bare "$t/upstream.git"
    git clone -q "$t/upstream.git" "$t/maint" 2> /dev/null
    echo hello > "$t/maint/README.md"
    git -C "$t/maint" add -A && git -C "$t/maint" commit -q -m "Initial commit" && git -C "$t/maint" push -q origin main
    git clone -q --bare "$t/upstream.git" "$t/fork.git"
    git clone -q "$t/fork.git" "$t/repo"
    git -C "$t/repo" remote add upstream "$t/upstream.git"
    git -C "$t/repo" fetch -q upstream
    repo="$t/repo"
}

@test "main follows upstream" {
    echo news > "$t/maint/news.txt"
    git -C "$t/maint" add -A && git -C "$t/maint" commit -q -m "News" && git -C "$t/maint" push -q origin main
    run bash fork-sync.sh "$repo"
    assert_success
    [ "$(git -C "$t/fork.git" rev-parse main)" = "$(git -C "$t/upstream.git" rev-parse main)" ]
}
