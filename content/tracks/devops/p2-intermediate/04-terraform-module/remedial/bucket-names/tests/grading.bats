load /opt/dojo/devops

@test "the module has the two variables and the two outputs" {
    run tf_variables
    assert_output $'buckets\nteam'
    run tf_outputs
    assert_output $'names\nshort_lived'
}
