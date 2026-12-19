setup() {
    source "$BATS_TEST_DIRNAME/helpers.sh"
    shop
    git -C "$repo" branch release/1.0
    put cart.py "def total(items):\n    return sum(items)\n\n\ndef tax(total):\n    return total * 0.2\n"
    commit "Add tax"
    put docs/setup.md "Install with pip.\nRun make.\n"
    commit "Document make"
    put README.md "# Shop\nFixed typo.\n"
    commit "Fix the README"
}

@test "backport: picks the fixes onto the release, with -x, and leaves the checkout alone" {
    put wip.txt "my work\n"
    before_main=$(id main)
    run team backport "$repo" release/1.0 main~1 main
    assert_success
    assert_output "$(printf 'pick %s Document make\npick %s Fix the README\nrelease/1.0: 2 picked, 0 skipped' "$(short main~1)" "$(short main)")"
    assert_equal "$(git -C "$repo" log --format=%s release/1.0)" "$(printf 'Fix the README\nDocument make\nStart the shop')"
    run git -C "$repo" log -1 --format=%b release/1.0
    assert_output "(cherry picked from commit $(id main))"
    assert_equal "$(id main)" "$before_main"
    assert_equal "$(git -C "$repo" symbolic-ref HEAD)" "refs/heads/main"
    assert_file_exists "$repo/wip.txt"
    assert_equal "$(git -C "$repo" worktree list | wc -l)" "1"
}

@test "backport: commits already on the release are skipped, even with another id" {
    git -C "$repo" switch -q release/1.0
    git -C "$repo" cherry-pick main~1 > /dev/null
    on main
    run team backport "$repo" release/1.0 main~1 main
    assert_success
    assert_line --index 0 "skip $(short main~1) Document make (already on release/1.0)"
    assert_line --index 2 "release/1.0: 1 picked, 1 skipped"
    run team backport "$repo" release/1.0 main~3
    assert_failure 2
    assert_output --partial "root commit"
}

@test "backport: a conflict changes nothing and names the files" {
    git -C "$repo" switch -q release/1.0
    put README.md "# Shop 1.0\n"
    commit "Name the release"
    on main
    before=$(state)
    run --separate-stderr team backport "$repo" release/1.0 main~1 main
    assert_failure 1
    assert_equal "$stderr" "$(printf 'team: %s Fix the README conflicts on release/1.0: README.md\nteam: nothing was changed; backport it by hand' "$(short main)")"
    assert_equal "$(state)" "$before"
}

@test "backport: refuses merges, unknown commits and a checked-out release" {
    branch side
    put side.txt "side\n"
    commit "Side work"
    on main
    git -C "$repo" merge -q --no-ff --no-edit side
    before=$(state)
    run team backport "$repo" release/1.0 HEAD
    assert_failure 2
    assert_output --partial "is a merge"
    run team backport "$repo" release/1.0 nope
    assert_failure 2
    run team backport "$repo" release/9 HEAD~1
    assert_failure 2
    git -C "$repo" switch -q release/1.0
    run team backport "$repo" release/1.0 main~1
    assert_failure 2
    assert_output --partial "checked out"
    on main
    assert_equal "$(state)" "$before"
}

@test "backport: the release may live in another worktree's branch list but not be checked out there" {
    git -C "$repo" worktree add -q "$BATS_TEST_TMPDIR/hotfix" release/1.0
    run team backport "$repo" release/1.0 main
    assert_failure 2
    git -C "$repo" worktree remove "$BATS_TEST_TMPDIR/hotfix"
    run team backport "$repo" release/1.0 main
    assert_success
}
