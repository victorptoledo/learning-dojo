load /opt/dojo/devops

@test "it can be started by hand, and nothing else starts it" {
    run wf links.yml '.on | keys | sort | join(",")'
    assert_output "schedule,workflow_dispatch"
}

@test "the token can only read the repository" {
    run wf links.yml '.permissions | tojson'
    assert_output '{"contents":"read"}'
}

@test "one job, check, on ubuntu-24.04 for at most 10 minutes" {
    run wf links.yml '.jobs | to_entries | map("\(.key) \(.value["runs-on"]) \(.value["timeout-minutes"])") | join(",")'
    assert_output "check ubuntu-24.04 10"
}

@test "it checks out the code, then runs the script on docs" {
    run step_index links.yml check '^actions/checkout@v7$'
    assert_output "0"
    script=$(step_index links.yml check '\./check-links\.sh docs')
    [ "$script" -gt 0 ] || fail "run ./check-links.sh docs after the checkout"
}
