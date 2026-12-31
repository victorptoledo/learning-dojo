setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    dir="$BATS_TEST_TMPDIR/down loads"
    mkdir -p "$dir/old"
    echo a > "$dir/Paper.pdf"
    echo b > "$dir/archive.zip"
    echo c > "$dir/photo 2.jpg"
    touch "$dir/report"
    echo hidden > "$dir/old/zebra"
    touch -d "2026-01-01 10:00" "$dir/Paper.pdf" "$dir/archive.zip" "$dir/report"
    touch -d "2026-01-09 10:00" "$dir/photo 2.jpg"
}

@test "counts, finds the newest and groups by letter" {
    run bash tidy.sh "$dir"
    assert_success
    assert_output "files: 4
empty: 1
newest: photo 2.jpg
by first letter:
2 p
1 a
1 r"
}

@test "links the newest file with a relative target" {
    run bash tidy.sh "$dir"
    assert_success
    [ "$(readlink "$dir/latest")" = "photo 2.jpg" ]
    [ "$(cat "$dir/latest")" = c ]
}

@test "a second run does not count the link and moves it" {
    bash tidy.sh "$dir"
    touch -d "2026-02-01 10:00" "$dir/archive.zip"
    run bash tidy.sh "$dir"
    assert_success
    assert_line "files: 4"
    assert_line "newest: archive.zip"
    [ "$(readlink "$dir/latest")" = "archive.zip" ]
}

@test "an empty folder gets no link" {
    mkdir "$BATS_TEST_TMPDIR/none"
    run bash tidy.sh "$BATS_TEST_TMPDIR/none"
    assert_success
    assert_output "files: 0"
    [ ! -L "$BATS_TEST_TMPDIR/none/latest" ]
}

@test "refuses anything that is not one directory" {
    run --separate-stderr bash tidy.sh "$dir/report"
    assert_failure 2
    assert_output ""
    [ "$stderr" = "usage: tidy.sh DIR" ]
    run bash tidy.sh
    assert_failure 2
}
