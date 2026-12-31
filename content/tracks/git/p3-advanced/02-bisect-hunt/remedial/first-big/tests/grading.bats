setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    here="$PWD"
    repo="$BATS_TEST_TMPDIR/shop"
    git init -q "$repo"
}

# bundle SIZE SUBJECT - commits a bundle of SIZE bytes (0: an empty file, a broken build).
bundle() {
    head -c "$1" /dev/zero | tr '\0' 'x' > "$repo/bundle.js"
    echo "$2" > "$repo/note.txt"
    git -C "$repo" add -A
    git -C "$repo" commit -q -m "$2"
}

@test "check.sh says good, bad or skip" {
    cd "$BATS_TEST_TMPDIR"
    printf '123456' > bundle.js
    run bash "$here/check.sh" 6
    assert_success
    run bash "$here/check.sh" 5
    assert_failure 1
    assert_output ""
    : > bundle.js
    run bash "$here/check.sh" 5
    assert_failure 125
    rm bundle.js
    run bash "$here/check.sh" 5
    assert_failure 125
}

@test "finds the first commit that is too big" {
    bundle 100 "Start"
    git -C "$repo" tag v1.0
    for i in 1 2 3 4 5; do bundle $((100 + i)) "Small change $i"; done
    bundle 900 "Add a date library"
    want=$(git -C "$repo" rev-parse --short HEAD)
    for i in 6 7 8; do bundle $((900 + i)) "Small change $i"; done
    run --separate-stderr bash firstbig.sh "$repo" v1.0 500
    assert_success
    assert_output "$want Add a date library"
    [ "$(git -C "$repo" symbolic-ref --short HEAD)" = main ]
    [ ! -e "$repo/.git/BISECT_LOG" ]
}

@test "skips broken builds on the way" {
    bundle 100 "Start"
    git -C "$repo" tag v1.0
    bundle 0 "Break the build"
    bundle 0 "Still broken"
    bundle 200 "Repair the build"
    bundle 800 "Bundle the fonts"
    want=$(git -C "$repo" rev-parse --short HEAD)
    bundle 801 "More text"
    run --separate-stderr bash firstbig.sh "$repo" v1.0 500
    assert_success
    assert_output "$want Bundle the fonts"
}

@test "wrong use prints the usage" {
    run --separate-stderr bash firstbig.sh "$repo" v1.0
    assert_failure 2
    [ "$stderr" = "usage: firstbig.sh REPO GOOD LIMIT" ]
}
