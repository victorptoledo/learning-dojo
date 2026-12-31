setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    repo="$BATS_TEST_TMPDIR/my shop"
    git init -q "$repo"
    in_repo commit -q --allow-empty -m "Start"
    in_repo switch -q -c fix/vat
    in_repo commit -q --allow-empty -m "Fix VAT"
    in_repo switch -q main
    in_repo merge -q --no-ff -m "Merge fix/vat" fix/vat
    in_repo branch docs
    in_repo switch -q -c search
    in_repo commit -q --allow-empty -m "Search"
    in_repo switch -q main
}

in_repo() { git -C "$repo" "$@"; }

branches() { in_repo for-each-ref --format='%(refname:lstrip=2)' refs/heads | tr '\n' ' '; }

@test "deletes merged branches and keeps the open one" {
    run bash broom.sh "$repo"
    assert_success
    assert_output "deleted docs
deleted fix/vat"
    [ "$(branches)" = "main search " ]
}

@test "a dry run deletes nothing" {
    run bash broom.sh -n "$repo"
    assert_success
    assert_output "would delete docs
would delete fix/vat"
    [ "$(branches)" = "docs fix/vat main search " ]
}

@test "keeps the branch that is checked out" {
    in_repo switch -q docs
    run bash broom.sh "$repo"
    assert_success
    assert_output "deleted fix/vat"
    [ "$(branches)" = "docs main search " ]
}

@test "compares with main and not with HEAD" {
    in_repo branch search-copy search
    in_repo switch -q search
    run bash broom.sh "$repo"
    assert_output "deleted docs
deleted fix/vat"
    [ "$(branches)" = "main search search-copy " ]
}

@test "says so when there is nothing to delete" {
    bash broom.sh "$repo"
    run bash broom.sh "$repo"
    assert_success
    assert_output "nothing to delete"
}

@test "reports wrong use on stderr" {
    run --separate-stderr bash broom.sh -n
    assert_failure 2
    [ "$stderr" = "usage: broom.sh [-n] REPO" ]
    in_repo branch -m main trunk
    run --separate-stderr bash broom.sh "$repo"
    assert_failure 1
    [ "$stderr" = "broom.sh: no branch main" ]
}
