load /opt/dojo/devops

# line CLIENT PATH STATUS
line() { jq -cn --arg c "$1" --arg p "$2" --argjson s "$3" '{client: $c, path: $p, status: $s, ua: "x"}'; }

@test "sorts by refusals, then by client" {
    run bash limited.sh < <(line b /x 429; line c /x 429; line c /x 429; line a /x 429; line z /x 200)
    assert_success
    assert_output "c refused 2 of 2 (100%) top /x
a refused 1 of 1 (100%) top /x
b refused 1 of 1 (100%) top /x"
}

@test "rounds the share" {
    run bash limited.sh < <(line a /x 429; line a /x 429; line a /x 200)
    assert_output "a refused 2 of 3 (67%) top /x"
}

@test "the top path counts only refusals, and a tie goes to the first name" {
    run bash limited.sh < <(line a /ok 200; line a /ok 200; line a /z 429; line a /b 429)
    assert_output "a refused 2 of 4 (50%) top /b"
}

@test "prints nothing when nobody was refused" {
    run bash limited.sh < <(line a /x 200; line b /x 503)
    assert_success
    assert_output ""
}

@test "an empty log is fine" {
    run bash limited.sh < /dev/null
    assert_success
    assert_output ""
}
