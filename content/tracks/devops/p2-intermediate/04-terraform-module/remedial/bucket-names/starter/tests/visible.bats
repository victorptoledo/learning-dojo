load /opt/dojo/devops

@test "both variables have a type" {
    run grep -c '^  type *= ' variables.tf
    assert_output "2"
}
