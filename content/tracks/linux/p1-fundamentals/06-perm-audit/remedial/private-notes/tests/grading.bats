setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    dir="$BATS_TEST_TMPDIR/my notes"
    mkdir -p "$dir/work"
    touch "$dir/run me.sh" "$dir/secret" "$dir/work/plan"
    chmod 755 "$dir" "$dir/run me.sh"
    chmod 600 "$dir/secret"
    chmod 640 "$dir/work/plan"
    chmod 711 "$dir/work"
}

mode() { stat -c %a "$dir/$1"; }

@test "closes files and directories and keeps the owner's bits" {
    run bash lock.sh "$dir"
    assert_success
    assert_output "closed run me.sh
closed work
closed work/plan"
    [ "$(mode 'run me.sh') $(mode work) $(mode work/plan) $(mode secret)" = "700 700 600 600" ]
}

@test "leaves the directory itself alone" {
    run bash lock.sh "$dir"
    assert_success
    [ "$(stat -c %a "$dir")" = 755 ]
}

@test "a dry run changes nothing" {
    run bash lock.sh -n "$dir"
    assert_success
    assert_output "open run me.sh
open work
open work/plan"
    [ "$(mode 'run me.sh') $(mode work) $(mode work/plan)" = "755 711 640" ]
}

@test "one bit is enough" {
    chmod 700 "$dir/run me.sh" "$dir/work"
    chmod 601 "$dir/work/plan"
    run bash lock.sh "$dir"
    assert_output "closed work/plan"
}

@test "a second run finds nothing" {
    bash lock.sh "$dir"
    run bash lock.sh "$dir"
    assert_success
    assert_output "all private"
}

@test "does not follow links" {
    touch "$BATS_TEST_TMPDIR/outside"
    chmod 644 "$BATS_TEST_TMPDIR/outside"
    ln -s "$BATS_TEST_TMPDIR/outside" "$dir/link"
    run bash lock.sh "$dir"
    assert_success
    refute_output --partial link
    [ "$(stat -c %a "$BATS_TEST_TMPDIR/outside")" = 644 ]
}

@test "refuses anything that is not one directory" {
    for args in "" "$dir/secret" "-n"; do
        run --separate-stderr bash lock.sh ${args:+"$args"}
        assert_failure 2
        assert_output ""
        [ "$stderr" = "usage: lock.sh [-n] DIR" ]
    done
}
