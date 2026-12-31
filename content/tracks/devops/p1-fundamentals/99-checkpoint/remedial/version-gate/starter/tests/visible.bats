load /opt/dojo/devops

@test "build waits for version" {
    run wf build.yml '.jobs.build.needs | if type == "array" then join(",") else . end'
    assert_output "version"
}
