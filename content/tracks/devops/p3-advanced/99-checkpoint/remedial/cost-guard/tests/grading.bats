load /opt/dojo/devops

@test "the prices have not changed" {
    run grep -cE '^ +(small  = 15|medium = 60|large  = 240)$' prices.tf
    assert_output "3"
}
