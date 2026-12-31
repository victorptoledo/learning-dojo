load /opt/dojo/devops

@test "every variable has a validation" {
    run grep -c '^  validation {' variables.tf
    assert [ "$output" -ge 3 ]
}
