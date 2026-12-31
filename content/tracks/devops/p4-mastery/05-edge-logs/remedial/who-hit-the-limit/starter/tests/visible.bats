load /opt/dojo/devops

@test "reports the example log" {
    run bash limited.sh access.jsonl
    assert_success
    assert_output "198.51.100.7 refused 3 of 4 (75%) top /search"
}
