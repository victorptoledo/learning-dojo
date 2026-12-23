load /opt/dojo/devops

@test "a page without a team wakes the on-call" {
    run amtool config routes test --config.file=alertmanager.yml severity=page
    assert_output "on-call"
}
