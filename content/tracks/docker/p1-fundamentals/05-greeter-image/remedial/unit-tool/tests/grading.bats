load /opt/dojo/facts

@test "arguments replace the default" {
    run cmd_out two
    assert_output "42 km = 26.1 mi
100 km = 62.1 mi"
}

@test "the script is the entry point and 1 the default argument" {
    run image_jq '.Config.Entrypoint | join(" ")'
    assert_output "/tool/miles.sh"
    run image_jq '.Config.Cmd | join(" ")'
    assert_output "1"
}

@test "works in /tool with one digit" {
    run image_jq '.Config.WorkingDir'
    assert_output "/tool"
    run image_env DIGITS
    assert_output "1"
}

@test "copies the folder but not what .dockerignore names" {
    grep -qE '^[[:space:]]*COPY[[:space:]]+\.[[:space:]]+(\.|\./|/tool/?)[[:space:]]*$' Dockerfile \
        || fail "the Dockerfile has no COPY . ."
    image_has_path /tool/miles.sh || fail "/tool/miles.sh is missing"
    for path in drafts tests README.md; do
        if image_has_path "/tool/$path"; then fail "/tool/$path is in the image"; fi
    done
}
