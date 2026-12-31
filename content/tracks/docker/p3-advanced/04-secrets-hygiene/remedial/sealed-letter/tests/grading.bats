load /opt/dojo/facts

@test "the sealed letter is the same, made in another stage" {
    grep -qiE '^[[:space:]]*FROM[[:space:]].*[[:space:]]AS[[:space:]]+seal[[:space:]]*$' Dockerfile \
        || fail "no stage is named seal"
    seal=$(cat seal.key letter.txt | sha256sum | cut -c1-16)
    run cmd_out default
    assert_output "$(cat letter.txt)
$seal"
}

@test "the last stage takes both files from the first" {
    last=$(awk 'toupper($1) == "FROM" { text = "" } { text = text $0 "\n" } END { printf "%s", text }' Dockerfile)
    grep -qE 'COPY[[:space:]].*--from=seal' <<< "$last" || fail "the last stage copies nothing from the stage seal"
    image_has_path /letter/letter.txt || fail "/letter/letter.txt is missing"
    image_has_path /letter/letter.seal || fail "/letter/letter.seal is missing"
}

@test "no key in the files or the variables" {
    run image_jq '.Config.Env | join(" ")'
    refute_output --partial "dojo-fake-seal"
    refute_output --partial "SEAL_HINT"
    if image_files | grep -qE 'seal\.key|^/?work(/|$)|/\.env$'; then fail "the key, .env or /work is in the image"; fi
}

@test ".dockerignore keeps .env out" {
    [ -f .dockerignore ] || fail "there is no .dockerignore"
    grep -qE '^(\*\*/)?/?\.env\*?[[:space:]]*$' .dockerignore || fail ".dockerignore does not name .env"
}
