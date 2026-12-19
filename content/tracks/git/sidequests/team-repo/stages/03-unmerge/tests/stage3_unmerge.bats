setup() {
    source "$BATS_TEST_DIRNAME/helpers.sh"
    shop
    branch coupons
    put coupons.py "def apply(total, code):\n    return total - 5\n"
    commit "Add coupons"
    put cart.py "def total(items):\n    return sum(items)  # coupons ready\n"
    commit "Prepare the cart for coupons"
    on main
    put README.md "# Shop\nOpen on Sundays.\n"
    commit "Opening hours"
    git -C "$repo" merge -q --no-ff --no-edit coupons
    put docs/setup.md "Install with pip.\nThen run the shop.\n"
    commit "Setup steps"
}

@test "unmerge: reverts the merge and keeps what came later" {
    merge=$(id HEAD~1)
    run team unmerge "$repo" "$merge"
    assert_success
    assert_output "reverted $(short "$merge"): Revert \"Merge branch 'coupons'\""
    assert_file_not_exists "$repo/coupons.py"
    run cat "$repo/cart.py"
    refute_output --partial "coupons ready"
    run cat "$repo/docs/setup.md"
    assert_output --partial "Then run the shop."
    run git -C "$repo" log -1 --format=%b
    assert_output --partial "This reverts commit $merge, reversing"
    assert_output --partial "changes made to $(id "$merge^1")."
}

@test "unmerge: only merges on the current branch, with a clean checkout" {
    run team unmerge "$repo" HEAD
    assert_failure 2
    assert_output --partial "is not a merge"
    branch other
    on main
    git -C "$repo" switch -q other
    git -C "$repo" reset -q --hard HEAD~2
    run team unmerge "$repo" main~1
    assert_failure 2
    assert_output --partial "not on the current branch"
    on main
    put README.md "dirty\n"
    run team unmerge "$repo" HEAD~1
    assert_failure 2
    assert_output --partial "uncommitted changes"
}

@test "merging the branch again after a revert brings nothing back: reland does" {
    team unmerge "$repo" HEAD~1
    on coupons
    put coupons.py "def apply(total, code):\n    return max(total - 5, 0)\n"
    commit "Never below zero"
    on main
    run git -C "$repo" merge --no-ff --no-edit coupons
    assert_failure
    assert_output --partial "CONFLICT (modify/delete): coupons.py"
    git -C "$repo" merge --abort
    run team reland "$repo" coupons
    assert_success
    assert_line --index 0 --regexp "^restored [0-9a-f]+: Reapply \"Merge branch 'coupons'\"$"
    assert_line --index 1 "merged coupons: Merge branch 'coupons'"
    run cat "$repo/coupons.py"
    assert_output --partial "max(total - 5, 0)"
    run cat "$repo/cart.py"
    assert_output --partial "coupons ready"
}

@test "reland: a branch that was never reverted is just merged, and a second reland restores nothing" {
    branch gifts
    put gifts.py "wrap = True\n"
    commit "Gift wrapping"
    on main
    run team reland "$repo" gifts
    assert_success
    assert_output "merged gifts: Merge branch 'gifts'"
    team unmerge "$repo" HEAD~2
    team reland "$repo" coupons
    on coupons
    put coupons.py "v3\n"
    commit "Coupons v3"
    on main
    run team reland "$repo" coupons
    assert_success
    assert_output "merged coupons: Merge branch 'coupons'"
}

@test "reland: a conflict leaves the branch where it was" {
    team unmerge "$repo" HEAD~1
    put coupons.py "something else entirely\n"
    commit "Coupons by another team"
    before=$(state)
    run team reland "$repo" coupons
    assert_failure 1
    assert_equal "$(state)" "$before"
}
