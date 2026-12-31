load /opt/dojo/facts

@test "runs as an ordinary user" {
    run compose_jq '.services.resizer.user'
    assert_output "10002:10002"
}
