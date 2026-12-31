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
    work "Start"
}

work() { git -C "$repo" commit -q --allow-empty -m "$1"; }
short() { git -C "$repo" rev-parse --short "$1"; }

@test "nothing is lost while a branch or a tag holds it" {
    work "One"
    git -C "$repo" tag keep
    git -C "$repo" reset -q --hard HEAD~1
    git -C "$repo" switch -q -c idea
    work "Idea"
    git -C "$repo" switch -q main
    run bash lost.sh "$repo"
    assert_success
    assert_output "nothing lost"
}

@test "finds the commits of a deleted branch, last visited first" {
    git -C "$repo" switch -q -c idea
    work "Idea one"
    one=$(short HEAD)
    work "Idea two"
    two=$(short HEAD)
    git -C "$repo" switch -q main
    git -C "$repo" branch -q -D idea
    work "Go on"
    run bash lost.sh "$repo"
    assert_success
    assert_output "$two Idea two
$one Idea one"
}

@test "a commit visited twice appears once" {
    work "Twice"
    hash=$(short HEAD)
    git -C "$repo" reset -q --hard HEAD~1
    git -C "$repo" reset -q --hard "$hash"
    git -C "$repo" reset -q --hard HEAD~1
    run bash lost.sh "$repo"
    assert_output "$hash Twice"
}

@test "an amended commit is lost too" {
    work "Typpo"
    hash=$(short HEAD)
    git -C "$repo" commit -q --amend --allow-empty -m "Typo"
    run bash lost.sh "$repo"
    assert_output "$hash Typpo"
}

@test "rescues a commit without moving you" {
    work "Precious"
    full=$(git -C "$repo" rev-parse HEAD)
    hash=$(short HEAD)
    git -C "$repo" reset -q --hard HEAD~1
    before=$(git -C "$repo" rev-parse HEAD)
    run bash lost.sh "$repo" "$hash"
    assert_success
    assert_output "rescued Precious on rescued-$hash"
    [ "$(git -C "$repo" rev-parse "rescued-$hash")" = "$full" ]
    [ "$(git -C "$repo" rev-parse HEAD) $(git -C "$repo" symbolic-ref --short HEAD)" = "$before main" ]
    run bash lost.sh "$repo"
    assert_output "nothing lost"
}

@test "reports an unknown hash and wrong use" {
    run --separate-stderr bash lost.sh "$repo" 1234567
    assert_failure 1
    [ "$stderr" = "lost.sh: no commit 1234567" ]
    run --separate-stderr bash lost.sh
    assert_failure 2
    [ "$stderr" = "usage: lost.sh REPO [HASH]" ]
}
