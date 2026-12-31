setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    src="$BATS_TEST_TMPDIR/my photos"
    dest="$BATS_TEST_TMPDIR/disk/photos"
    mkdir -p "$src/old"
    echo beach > "$src/b 1.jpg"
    echo city > "$src/City.jpg"
    echo draft > "$src/.hidden"
    echo older > "$src/old/x.jpg"
}

@test "copies in byte order and skips hidden files and folders" {
    run bash mirror.sh "$src" "$dest"
    assert_success
    assert_output "copied City.jpg
copied b 1.jpg
2 copied, 0 same, 0 conflicts"
    [ "$(find "$dest" -type f ! -name .lock | wc -l)" -eq 2 ]
}

@test "a second run copies nothing" {
    bash mirror.sh "$src" "$dest"
    echo new > "$src/new.jpg"
    run bash mirror.sh "$src" "$dest"
    assert_success
    assert_output "copied new.jpg
1 copied, 2 same, 0 conflicts"
}

@test "never overwrites a photo with other content" {
    mkdir -p "$dest"
    echo CITY > "$dest/City.jpg"
    run --separate-stderr bash mirror.sh "$src" "$dest"
    assert_failure 1
    assert_output "copied b 1.jpg
1 copied, 0 same, 1 conflicts"
    [ "$stderr" = "mirror.sh: conflict: City.jpg" ]
    [ "$(cat "$dest/City.jpg")" = CITY ]
}

@test "never deletes a photo" {
    bash mirror.sh "$src" "$dest"
    rm "$src/City.jpg"
    run bash mirror.sh "$src" "$dest"
    assert_output "0 copied, 1 same, 0 conflicts"
    [ -f "$dest/City.jpg" ]
}

@test "does not wait for another run" {
    mkdir -p "$dest"
    exec 8> "$dest/.lock"
    flock 8
    run --separate-stderr timeout 5 bash mirror.sh "$src" "$dest" 8>&-
    assert_failure 75
    assert_output ""
    [ "$stderr" = "mirror.sh: already running" ]
    [ ! -e "$dest/City.jpg" ]
    exec 8>&-
    run bash mirror.sh "$src" "$dest"
    assert_success
}

@test "wrong use prints the usage" {
    run --separate-stderr bash mirror.sh "$BATS_TEST_TMPDIR/none" "$dest"
    assert_failure 2
    [ "$stderr" = "usage: mirror.sh SRC DEST" ]
    [ ! -e "$dest" ]
    run bash mirror.sh "$src"
    assert_failure 2
}
