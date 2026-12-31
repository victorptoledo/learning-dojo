load /opt/dojo/facts

# The Dockerfile with comments dropped and continuation lines joined: one instruction per line.
instructions() {
    grep -v -E '^[[:space:]]*#' Dockerfile | sed -e ':a' -e '/\\[[:space:]]*$/N; s/\\[[:space:]]*\n/ /; ta'
}

@test "the label has the same version" {
    run image_label org.opencontainers.image.version
    assert_output "2.5.0"
}

@test "the version stands once, before the first FROM" {
    [ "$(instructions | grep -o '2\.5\.0' | wc -l)" -eq 1 ] || fail "2.5.0 must stand once in the Dockerfile"
    before=$(instructions | sed '/^[[:space:]]*FROM/,$d')
    grep -qE '^[[:space:]]*ARG[[:space:]]+VERSION="?2\.5\.0"?[[:space:]]*$' <<< "$before" \
        || fail "no ARG VERSION=2.5.0 before the first FROM"
}

@test "go build has a cache mount" {
    step=$(instructions | grep -E '^[[:space:]]*RUN[[:space:]].*go build' | head -n 1)
    grep -qE -- '--mount=[^[:space:]]*type=cache' <<< "$step" || fail "go build has no cache mount"
    grep -qE -- '--mount=[^[:space:]]*target=/root/\.cache/go-build' <<< "$step" \
        || fail "the cache mount is not on /root/.cache/go-build"
}

@test "go.mod is copied on its own before the code" {
    mod=$(instructions | grep -nE '^[[:space:]]*COPY[[:space:]]+go\.mod[[:space:]]+[^[:space:]]+[[:space:]]*$' | head -n 1 | cut -d: -f1)
    code=$(instructions | grep -nE '^[[:space:]]*COPY[[:space:]].*(main|\*)\.go' | head -n 1 | cut -d: -f1)
    [ -n "$mod" ] || fail "go.mod has no COPY of its own"
    [ -n "$code" ] || fail "main.go is not copied by its name"
    [ "$mod" -lt "$code" ] || fail "go.mod is copied after the code"
}
