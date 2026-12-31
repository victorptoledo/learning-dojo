load /opt/dojo/facts

@test "the image works like a command" {
    run cmd_out year
    assert_output "MMXXVI"
    run cmd_err bad
    assert_output "roman: want a number from 1 to 3999"
}

@test "the program is the exec-form entry point" {
    run image_jq '.Config.Entrypoint | join(" ")'
    assert_output "/roman"
}

@test "has the program and no shell, compiler or source" {
    image_has_path /roman || fail "/roman is missing"
    for path in /bin/sh /usr/local/go /src /etc/alpine-release; do
        if image_has_path "$path"; then fail "$path is in the image"; fi
    done
}

@test "is one layer on top of nothing" {
    run image_layers
    assert_output "1"
}

@test "runs as a user without rights" {
    run image_user
    assert_output "65534:65534"
}
