setup() {
    source "$BATS_TEST_DIRNAME/helpers.sh"
    shop
}

@test "preview: a clean merge" {
    branch feature
    put new.py "print('hi')\n"
    commit "Add new.py"
    on main
    put README.md "# Shop\nNow with a readme.\n"
    commit "Explain the shop"
    before=$(state)
    run team preview "$repo" feature main
    assert_success
    assert_output "clean: feature merges into main without conflicts"
    assert_equal "$(state)" "$before"
}

@test "preview: conflicts with their type, sorted by path, and nothing changes" {
    branch feature
    put cart.py "def total(items):\n    return round(sum(items), 2)\n"
    git -C "$repo" rm -q docs/setup.md
    put README.md "# Shop (feature)\n"
    commit "Round totals, drop setup"
    on main
    put cart.py "def total(items):\n    return sum(i.price for i in items)\n"
    put docs/setup.md "Install with uv.\n"
    put README.md "# Shop (main)\n"
    put extra.txt "untracked work in progress\n"
    git -C "$repo" add cart.py docs/setup.md README.md
    git -C "$repo" commit -q -m "Prices from items"
    before=$(state)
    run team preview "$repo" feature main
    assert_failure 1
    assert_output "$(printf 'conflict content README.md\nconflict content cart.py\nconflict modify/delete docs/setup.md')"
    assert_equal "$(state)" "$before"
    assert_file_exists "$repo/extra.txt"
}

@test "preview: add/add, in either direction" {
    branch a
    put config.toml "port = 1\n"
    commit "Config on a"
    on main
    branch b
    put config.toml "port = 2\n"
    commit "Config on b"
    run team preview "$repo" a b
    assert_failure 1
    assert_output "conflict add/add config.toml"
    run team preview "$repo" b a
    assert_failure 1
    assert_output "conflict add/add config.toml"
}

@test "preview: up to date and fast-forward" {
    branch feature
    put new.py "x = 1\n"
    commit "Add new.py"
    run team preview "$repo" main feature
    assert_success
    assert_output "up to date: main is already in feature"
    run team preview "$repo" feature main
    assert_success
    assert_output "fast-forward: main can move to feature"
}

@test "preview: works on any revision, even with another branch checked out" {
    branch feature
    put cart.py "changed on feature\n"
    commit "Change cart on feature"
    on main
    put cart.py "changed on main\n"
    commit "Change cart on main"
    git -C "$repo" switch -q --detach HEAD~1
    run team preview "$repo" "$(id feature)" main
    assert_failure 1
    assert_output "conflict content cart.py"
    run team preview "$repo" feature~1 main
    assert_success
    assert_output "up to date: feature~1 is already in main"
}

@test "preview: bad arguments exit 2" {
    run team preview "$repo" nope main
    assert_failure 2
    assert_output --partial "unknown revision: nope"
    run team preview "$BATS_TEST_TMPDIR" main main
    assert_failure 2
    run team preview "$repo" main
    assert_failure 2
    run team frobnicate "$repo"
    assert_failure 2
}
