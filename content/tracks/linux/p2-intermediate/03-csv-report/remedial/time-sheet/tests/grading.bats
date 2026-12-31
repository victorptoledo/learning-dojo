setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    sheet="$BATS_TEST_TMPDIR/my sheet"
}

@test "keeps one project" {
    run bash hours.sh -p website sheet.txt
    assert_success
    assert_output "ada 1.50
bruno 0.75
total 2.25"
}

@test "a project name must match completely" {
    printf '%s\n' "ada;web;60" "ada;website;60" "ada;web app;60" > "$sheet"
    run bash hours.sh -p web "$sheet"
    assert_output "ada 1.00
total 1.00"
}

@test "bad minutes are reported by line and skipped" {
    printf '%s\n' "# sheet" "" "zoe;app;60" "ada;app;an hour" "Bea;app;-5" "ada;app;20" "eve;app" > "$sheet"
    run --separate-stderr bash hours.sh "$sheet"
    assert_success
    assert_output "ada 0.33
zoe 1.00
total 1.33"
    [ "$stderr" = "hours.sh: line 4: bad minutes
hours.sh: line 5: bad minutes
hours.sh: line 7: bad minutes" ]
}

@test "sorts in byte order" {
    printf '%s\n' "bo;a;60" "al;a;60" "Cy;a;60" "di;a;60" > "$sheet"
    run bash hours.sh "$sheet"
    assert_output "Cy 1.00
al 1.00
bo 1.00
di 1.00
total 4.00"
}

@test "no work gives a zero total" {
    run bash hours.sh -p garden sheet.txt
    assert_success
    assert_output "total 0.00"
}

@test "wrong use prints the usage" {
    for args in "-x sheet.txt" "-p" "" "sheet.txt sheet.txt"; do
        # shellcheck disable=SC2086
        run --separate-stderr bash hours.sh $args
        assert_failure 2
        assert_output ""
        [ "$stderr" = "usage: hours.sh [-p PROJECT] FILE" ]
    done
}
