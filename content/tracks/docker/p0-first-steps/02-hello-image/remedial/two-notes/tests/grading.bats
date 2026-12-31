load /opt/dojo/facts

@test "another command runs in the same folder" {
    run cmd_out friday
    assert_output "Call Grandma, then buy bread."
    run cmd_status friday
    assert_output "0"
}

@test "both notes are in /notes" {
    image_has_path /notes/monday.txt || fail "/notes/monday.txt is missing"
    image_has_path /notes/friday.txt || fail "/notes/friday.txt is missing"
    run image_jq '.Config.WorkingDir'
    assert_output "/notes"
}

@test "has the description label" {
    run image_label org.opencontainers.image.description
    assert_output "Notes for the week"
}

@test "the command is in exec form" {
    run image_jq '.Config.Cmd | join(" ")'
    assert_output "cat monday.txt"
}
