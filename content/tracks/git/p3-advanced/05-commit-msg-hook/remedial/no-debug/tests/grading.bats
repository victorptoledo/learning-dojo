setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    hook="$PWD/pre-commit.sh"
    repo="$BATS_TEST_TMPDIR/shop"
    git init -q "$repo"
    cd "$repo"
    mkdir docs
    printf 'a\nb\nc\nd\n' > cart.js
    printf 'old DO NOT COMMIT\nx\n' > docs/old.md
    git add .
    git commit -q -m "Start"
}

last="pre-commit: remove the lines above, or use --no-verify"

@test "a clean commit passes in silence" {
    echo e >> cart.js
    git add .
    run bash "$hook"
    assert_success
    assert_output ""
}

@test "finds every line with its number in the new file" {
    printf 'a\nnew\nb\nc // debugger;\nd\nDO NOT COMMIT\n' > cart.js
    printf 'x\ny debugger; DO NOT COMMIT\n' > docs/new.md
    git add .
    run --separate-stderr bash "$hook"
    assert_failure 1
    [ "$stderr" = "cart.js:4: debugger;
cart.js:6: DO NOT COMMIT
docs/new.md:2: debugger;
$last" ]
}

@test "judges the index and not the working tree" {
    echo "debugger;" >> cart.js
    git add cart.js
    printf 'a\nb\nc\nd\n' > cart.js
    run --separate-stderr bash "$hook"
    assert_failure 1
    git add cart.js
    echo "debugger;" >> cart.js
    run bash "$hook"
    assert_success
}

@test "old lines and removed lines are fine" {
    printf 'old DO NOT COMMIT\nx\ny\n' > docs/old.md
    git add .
    run bash "$hook"
    assert_success
    printf 'x\n' > docs/old.md
    git add .
    run bash "$hook"
    assert_success
}

@test "an added line that looks like a header is only a line" {
    printf 'a\nb\n++ b/fake.js\ndebugger;\nc\nd\n' > cart.js
    git add .
    run --separate-stderr bash "$hook"
    [ "$stderr" = "cart.js:4: debugger;
$last" ]
}

@test "stops a real commit" {
    cp "$hook" .git/hooks/pre-commit
    chmod +x .git/hooks/pre-commit
    echo "debugger;" >> cart.js
    run git commit -q -a -m "Try"
    assert_failure
    assert_line "cart.js:5: debugger;"
    [ "$(git rev-list --count HEAD)" = 1 ]
    printf 'a\nb\n' > cart.js
    run git commit -q -a -m "Clean"
    assert_success
}
