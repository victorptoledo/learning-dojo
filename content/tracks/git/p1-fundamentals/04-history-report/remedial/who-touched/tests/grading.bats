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
    mkdir "$repo/src"
    change "Ada <ada@x.test>" 2026-11-02 "Add cart" src/cart.sh 1
    change "Bea <bea@x.test>" 2026-11-05 "Write the README" README.md 1
    change "Ada L. <ada@x.test>" 2026-11-09 "Use a tax table" src/cart.sh 2
    change "Bea <bea@x.test>" 2026-11-14 "Round prices: again" src/cart.sh 3
}

# change AUTHOR DAY SUBJECT FILE TEXT
change() {
    echo "$5" > "$repo/$4"
    git -C "$repo" add -A
    GIT_COMMITTER_DATE="2026-12-01T10:00:00Z" \
        git -C "$repo" commit -q --author="$1" --date="$2T10:00:00Z" -m "$3"
}

@test "newest first, with author dates and different e-mails" {
    run bash touched.sh "$repo" src/cart.sh
    assert_success
    assert_output "2026-11-14 Bea: Round prices: again
2026-11-09 Ada L.: Use a tax table
2026-11-02 Ada: Add cart
commits: 3
people: 2"
}

@test "a deleted file keeps its history" {
    git -C "$repo" rm -q README.md
    GIT_AUTHOR_DATE="2026-11-20T10:00:00Z" git -C "$repo" commit -q -m "Drop the README"
    run bash touched.sh "$repo" README.md
    assert_success
    assert_output "2026-11-20 Dojo Tester: Drop the README
2026-11-05 Bea: Write the README
commits: 2
people: 2"
}

@test "other branches do not count" {
    git -C "$repo" switch -q -c idea
    change "Eve <eve@x.test>" 2026-11-21 "Try" src/cart.sh 9
    git -C "$repo" switch -q -
    run bash touched.sh "$repo" src/cart.sh
    assert_line "commits: 3"
}

@test "a path without history is an error" {
    echo new > "$repo/new.txt"
    run --separate-stderr bash touched.sh "$repo" new.txt
    assert_failure 1
    assert_output ""
    [ "$stderr" = "touched.sh: no history: new.txt" ]
}

@test "wrong use prints the usage" {
    run --separate-stderr bash touched.sh "$repo"
    assert_failure 2
    [ "$stderr" = "usage: touched.sh REPO PATH" ]
}
