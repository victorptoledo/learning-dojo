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
    commit_in "$repo" old.sh "old" "Add old"
    git -C "$repo" switch -q -c cart
    commit_in "$repo" cart.sh "1" "Add cart"
    commit_in "$repo" tax.sh "tax" "Add tax"
    commit_in "$repo" cart.sh "2" "Round prices"
    commit_in "$repo" docs.md "docs" "Write docs"
}

# commit_in DIR FILE TEXT SUBJECT - writes TEXT into FILE and commits it.
commit_in() {
    printf '%s\n' "$3" > "$1/$2"
    git -C "$1" add "$2"
    git -C "$1" commit -q -m "$4"
}

subjects() { git -C "$repo" log --format=%s main..HEAD | tr '\n' ','; }

@test "aims at the newest commit that changed the file" {
    echo 3 > "$repo/cart.sh"
    run bash fixthat.sh "$repo" main cart.sh
    assert_success
    assert_output "fixed: Round prices"
    [ "$(subjects)" = "Write docs,Round prices,Add tax,Add cart," ]
    [ "$(git -C "$repo" show HEAD~1:cart.sh)" = 3 ]
    [ "$(git -C "$repo" show HEAD~3:cart.sh)" = 1 ]
    [ -z "$(git -C "$repo" status --porcelain)" ]
}

@test "leaves the commits before the target alone" {
    tax=$(git -C "$repo" rev-parse HEAD~2)
    echo 3 > "$repo/cart.sh"
    bash fixthat.sh "$repo" main cart.sh
    [ "$(git -C "$repo" rev-parse HEAD~2)" = "$tax" ]
}

@test "works on the first commit of the branch" {
    echo "tax 2" > "$repo/tax.sh"
    bash fixthat.sh "$repo" main tax.sh
    [ "$(git -C "$repo" show HEAD~2:tax.sh)" = "tax 2" ]
    git -C "$repo" merge-base --is-ancestor main HEAD
}

@test "never rewrites the base" {
    before=$(git -C "$repo" rev-parse HEAD)
    echo "older" > "$repo/old.sh"
    run --separate-stderr bash fixthat.sh "$repo" main old.sh
    assert_failure 1
    [ "$stderr" = "fixthat.sh: no commit to fix for old.sh" ]
    [ "$(git -C "$repo" rev-parse HEAD)" = "$before" ]
    [ "$(cat "$repo/old.sh")" = "older" ]
}

@test "needs a change" {
    before=$(git -C "$repo" rev-parse HEAD)
    run --separate-stderr bash fixthat.sh "$repo" main cart.sh
    assert_failure 1
    [ "$stderr" = "fixthat.sh: no change in cart.sh" ]
    [ "$(git -C "$repo" rev-parse HEAD)" = "$before" ]
}

@test "a staged change works too" {
    echo 3 > "$repo/cart.sh"
    git -C "$repo" add cart.sh
    run bash fixthat.sh "$repo" main cart.sh
    assert_output "fixed: Round prices"
}

@test "wrong use prints the usage" {
    run --separate-stderr bash fixthat.sh "$repo" main
    assert_failure 2
    [ "$stderr" = "usage: fixthat.sh REPO BASE FILE" ]
}
