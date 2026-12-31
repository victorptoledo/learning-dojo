load /opt/dojo/facts

@test "the program is process 1 and beats" {
    run container_logs
    assert_line "pid 1, every 2 s"
    assert_line "beat 1: hello"
}

@test "starts with an exec-form CMD" {
    run image_jq '.Config.Cmd | join(" ")'
    assert_output "sh beat.sh"
}

@test "works in /app with its settings" {
    run image_jq '.Config.WorkingDir'
    assert_output "/app"
    run image_env EVERY
    assert_output "2"
    run image_env STATE
    assert_output "/state"
}

@test "the state is a volume" {
    run image_jq '.Config.Volumes // {} | keys | join(" ")'
    assert_output "/state"
    image_has_path /state || fail "/state is not in the image"
}

@test "the words are copied before the program" {
    words=$(image_history | grep -n 'COPY.*words.txt' | head -n 1 | cut -d: -f1)
    beat=$(image_history | grep -n 'COPY.*beat.sh' | head -n 1 | cut -d: -f1)
    [ -n "$words" ] || fail "no step copies words.txt by its name"
    [ -n "$beat" ] || fail "no step copies beat.sh by its name"
    [ "$words" -lt "$beat" ] || fail "words.txt must come first, in a step of its own"
}
