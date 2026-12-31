load /opt/dojo/devops

@test "it runs on pull requests with a read-only token" {
    run wf build.yml '.on | if type == "string" then . elif type == "array" then join(",") else keys | join(",") end'
    assert_output "pull_request"
    run wf build.yml '.permissions | tojson'
    assert_output '{"contents":"read"}'
}

@test "both jobs have a timeout" {
    run wf build.yml '[.jobs[] | .["timeout-minutes"] | type] | join(",")'
    assert_output "number,number"
}

@test "both jobs use the pinned checkout and leave no token behind" {
    run wf build.yml '[.jobs.version, .jobs.build | .steps[0] | "\(.uses) \(.with["persist-credentials"])"] | unique | join(",")'
    assert_output "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 false"
}

@test "the step read writes the version to GITHUB_OUTPUT" {
    run wf build.yml '.jobs.version.steps[] | select(.id == "read") | .run'
    assert_output --partial 'version='
    assert_output --partial 'GITHUB_OUTPUT'
    script=$output
    GITHUB_OUTPUT=$BATS_TEST_TMPDIR/out bash -c "$script"
    run cat "$BATS_TEST_TMPDIR/out"
    assert_output "version=2.4.0"
}

@test "the job version publishes the output" {
    run wf build.yml '.jobs.version.outputs.version | gsub("\\s"; "")'
    assert_output '${{steps.read.outputs.version}}'
}

@test "build runs for linux and darwin, and one failure does not stop the other" {
    run wf build.yml '.jobs.build.strategy | "\(.matrix.os | sort | join(",")) \(.["fail-fast"])"'
    assert_output "darwin,linux false"
}

@test "the last step gets both values through env" {
    run wf build.yml '.jobs.build | (.env // {}) + (.steps[-1].env // {}) | "\(.TARGET) \(.VERSION)" | gsub("\\s+"; "")'
    assert_output '${{matrix.os}}${{needs.version.outputs.version}}'
    run wf build.yml '.jobs.build.steps[-1].run'
    assert_output --partial './build.sh "$TARGET" "$VERSION"'
}
