load /opt/dojo/devops

@test "no expression is pasted into a script" {
    run wf triage.yml '[.jobs[].steps[].run // "" | select(contains("${{"))] | length'
    assert_output "0"
}
