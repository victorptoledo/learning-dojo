load /opt/dojo/facts

@test "the logs show the work" {
    run container_logs
    assert_line "worker: ready"
    assert_line "worker: 1 letters"
}

@test "the worker is process 1" {
    run container_logs
    assert_line "worker: pid 1"
}

@test "still runs as postman" {
    run image_user
    assert_output --regexp '^postman(:.*)?$'
    run container_logs
    assert_line "worker: user postman"
}

@test "/data is still a volume and the script the same" {
    run image_jq '.Config.Volumes // {} | keys | join(" ")'
    assert_output "/data"
    run container_logs
    assert_line "worker: ready"
    refute_output --partial "cannot write"
}
