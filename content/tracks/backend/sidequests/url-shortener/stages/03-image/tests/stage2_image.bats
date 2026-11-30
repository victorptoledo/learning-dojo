load /opt/dojo/facts

# POST /links from inside the container's network; prints the body.
create() {
    curl --silent --show-error --max-time 5 -X POST -H 'Content-Type: application/json' \
        --data "{\"url\": \"$1\"}" http://localhost:8080/links
}

@test "builds in at least two stages" {
    stages=$(grep -c -i -E '^[[:space:]]*FROM[[:space:]]' Dockerfile)
    [ "$stages" -ge 2 ] || fail "the Dockerfile has $stages FROM line(s)"
}

@test "ships the binary and no Go toolchain, sources or tests" {
    ! image_has_path /usr/local/go || fail "/usr/local/go is in the final image"
    found=$(image_files | grep -E '(\.go|go\.mod|\.bats|\.yaml)$' | head -n 3 | tr '\n' ' ')
    [ -z "$found" ] || fail "found files that do not belong in the image: $found"
}

@test "the image is at most 20 MB" {
    size=$(image_size_mb)
    [ "$size" -le 20 ] || fail "the image is $size MB"
}

@test "runs as a numeric non-root user" {
    run image_user
    assert_output --regexp '^[1-9][0-9]*(:[0-9]+)?$'
}

@test "declares the port, the settings and the data volume" {
    run image_env PORT
    assert_output "8080"
    run image_env DATA_FILE
    assert_output "/data/links.jsonl"
    run image_ports
    assert_output "8080/tcp"
    run image_jq '.Config.Volumes // {} | keys | join(" ")'
    assert_output "/data"
}

@test "starts the shortener command in exec form" {
    run image_jq '((.Config.Entrypoint // []) + (.Config.Cmd // [])) | join(" ")'
    refute_output --partial "/bin/sh -c"
    assert_output --partial "shortener"
}

@test "the health check is the command's own probe in exec form" {
    run image_healthcheck
    assert_output --regexp '^CMD .*-healthcheck$'
}

@test "the container becomes healthy" {
    run container_health
    assert_output "healthy"
}

@test "answers ok on /healthz" {
    run http_get 8080 /healthz
    assert_success
    assert_output --partial '"status"'
}

@test "creates a link on the data volume and redirects to it" {
    http_get 8080 /healthz > /dev/null
    run create "https://example.com/from-the-image"
    assert_success
    code=$(jq -r .code <<< "$output")
    [[ "$code" =~ ^[A-Za-z0-9]{7}$ ]] || fail "POST /links answered: $output"
    run curl --silent --output /dev/null --write-out '%{http_code} %{redirect_url}' "http://localhost:8080/$code"
    assert_output "301 https://example.com/from-the-image"
}

@test "an unknown code is 404" {
    http_get 8080 /healthz > /dev/null
    run http_status 8080 /Zz9Zz9Z
    assert_output "404"
}
