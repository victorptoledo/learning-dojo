load /opt/dojo/facts

@test "the base image is pinned by digest" {
    grep -qE '^[[:space:]]*FROM[[:space:]]+alpine:3\.24@sha256:[0-9a-f]{64}([[:space:]]|$)' Dockerfile \
        || fail "FROM has no digest"
}
