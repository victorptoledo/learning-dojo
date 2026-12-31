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
    commit_in "$repo" README.md "# Shop" "Start"
    commit_in "$repo" "price list.txt" "10" "Add prices"
    git -C "$repo" switch -q -c sale
    commit_in "$repo" "price list.txt" "8" "Lower prices"
    commit_in "$repo" sale.txt "sale" "Announce the sale"
    git -C "$repo" switch -q main
}

# commit_in DIR FILE TEXT SUBJECT - writes TEXT into FILE and commits it.
commit_in() {
    printf '%s\n' "$3" > "$1/$2"
    git -C "$1" add "$2"
    git -C "$1" commit -q -m "$4"
}

@test "an old branch is merged already" {
    git -C "$repo" branch old HEAD~1
    run bash willmerge.sh "$repo" old
    assert_success
    assert_output "already merged"
}

@test "counts the commits of a fast-forward" {
    run bash willmerge.sh "$repo" sale
    assert_success
    assert_output "fast-forward: 2 commits"
}

@test "a clean merge leaves everything as it was" {
    commit_in "$repo" README.md "# My shop" "Rename the shop"
    echo draft > "$repo/sale.txt"
    before=$(git -C "$repo" rev-parse HEAD sale)
    run bash willmerge.sh "$repo" sale
    assert_success
    assert_output "clean merge: 2 commits"
    [ "$(git -C "$repo" rev-parse HEAD sale)" = "$before" ]
    [ "$(cat "$repo/sale.txt")" = draft ]
    [ ! -e "$repo/.git/MERGE_HEAD" ]
}

@test "names each conflicted file" {
    commit_in "$repo" "price list.txt" "12" "Raise prices"
    commit_in "$repo" sale.txt "no sale" "Say no"
    echo "# my edit" > "$repo/README.md"
    run bash willmerge.sh "$repo" sale
    assert_failure 1
    assert_output "conflict: price list.txt
conflict: sale.txt"
    [ "$(cat "$repo/price list.txt")" = 12 ]
    [ "$(cat "$repo/README.md")" = "# my edit" ]
}

@test "reports an unknown branch and wrong use" {
    run --separate-stderr bash willmerge.sh "$repo" nope
    assert_failure 2
    [ "$stderr" = "willmerge.sh: no branch nope" ]
    run --separate-stderr bash willmerge.sh "$repo"
    assert_failure 2
    [ "$stderr" = "usage: willmerge.sh REPO BRANCH" ]
}
