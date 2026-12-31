load /opt/dojo/facts

@test "the image has no password" {
    run image_env PASSWORD
    assert_output ""
    run image_env PASSWORD_FILE
    assert_output "/run/secrets/door_password"
    run image_history
    refute_output --partial "dojo-fake-sesame"
    if image_files | grep -q 'password\.txt$'; then fail "password.txt is in the image"; fi
}

@test "the labels say what it is" {
    run image_label org.opencontainers.image.version
    assert_output "1.2.0"
    run image_label org.opencontainers.image.source
    assert_output --regexp '^https://.+'
    grep -qE '^[[:space:]]*ARG[[:space:]]+VERSION=' Dockerfile || fail "there is no ARG VERSION"
}

@test "runs as 10001 and starts without a password" {
    run image_user
    assert_output "10001:10001"
    run container_logs
    assert_line "door: no password"
    assert_line "door: user 10001"
    run container_status
    assert_output "running"
}

@test "compose runs the release with few rights" {
    run compose_jq '.services.door | "\(.image) \(.read_only) \(.cap_drop // [] | join(","))"'
    assert_output "ghcr.io/dojo-example/door:1.2.0 true ALL"
}

@test "compose gives the password as a file" {
    run compose_jq '.services.door.secrets // [] | map(.source) | join(",")'
    assert_output "door_password"
    run compose_jq '.secrets.door_password.file // "" | test("secrets/password\\.txt$")'
    assert_output "true"
    run compose_jq 'tostring | test("dojo-fake-sesame")'
    assert_output "false"
}
