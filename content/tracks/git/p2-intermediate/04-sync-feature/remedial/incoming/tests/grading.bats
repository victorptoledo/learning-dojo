setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    origin="$BATS_TEST_TMPDIR/origin.git"
    repo="$BATS_TEST_TMPDIR/me"
    other="$BATS_TEST_TMPDIR/colleague"
    git init -q --bare "$origin"
    git clone -q "$origin" "$other" 2> /dev/null
    commit_in "$other" README.md "# Shop" "Start"
    git -C "$other" push -q origin main
    git clone -q "$origin" "$repo"
}

# commit_in DIR FILE TEXT SUBJECT - writes TEXT into FILE and commits it.
commit_in() {
    printf '%s\n' "$3" > "$1/$2"
    git -C "$1" add "$2"
    git -C "$1" commit -q -m "$4"
}

head_of() { git -C "$1" rev-parse HEAD; }

@test "says up to date" {
    run bash incoming.sh "$repo"
    assert_success
    assert_output "up to date"
}

@test "lists new commits from the oldest" {
    commit_in "$other" cart.txt "cart" "Add cart"
    commit_in "$other" tax.txt "tax" "Add tax rules"
    git -C "$other" push -q origin main
    run bash incoming.sh "$repo"
    assert_success
    assert_output "+ Add cart
+ Add tax rules
moved forward by 2"
    [ "$(head_of "$repo")" = "$(head_of "$other")" ]
}

@test "counts what you did not push" {
    commit_in "$repo" mine.txt "mine" "My work"
    before=$(head_of "$repo")
    run bash incoming.sh "$repo"
    assert_success
    assert_output "you have 1 to push"
    [ "$(head_of "$repo")" = "$before" ]
}

@test "changes nothing when both sides moved" {
    commit_in "$repo" mine.txt "mine" "My work"
    commit_in "$repo" mine.txt "mine 2" "More work"
    commit_in "$other" cart.txt "cart" "Add cart"
    git -C "$other" push -q origin main
    before=$(head_of "$repo")
    run bash incoming.sh "$repo"
    assert_failure 1
    assert_output "+ Add cart
diverged: 2 here, 1 there"
    [ "$(head_of "$repo")" = "$before" ]
}

@test "keeps uncommitted changes in other files" {
    commit_in "$other" cart.txt "cart" "Add cart"
    git -C "$other" push -q origin main
    echo "my draft" > "$repo/README.md"
    run bash incoming.sh "$repo"
    assert_success
    assert_line "moved forward by 1"
    [ "$(cat "$repo/README.md")" = "my draft" ]
}

@test "stops when a local change is in the way" {
    commit_in "$other" README.md "# Better shop" "Improve the README"
    git -C "$other" push -q origin main
    echo "my draft" > "$repo/README.md"
    before=$(head_of "$repo")
    run --separate-stderr bash incoming.sh "$repo"
    assert_failure 1
    assert_output "+ Improve the README"
    [ "$stderr" = "incoming.sh: local changes are in the way" ]
    [ "$(cat "$repo/README.md")" = "my draft" ]
    [ "$(head_of "$repo")" = "$before" ]
}

@test "wrong use prints the usage" {
    run --separate-stderr bash incoming.sh
    assert_failure 2
    [ "$stderr" = "usage: incoming.sh REPO" ]
}
