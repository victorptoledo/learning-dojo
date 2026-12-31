load /opt/dojo/devops

@test "the queues are created with for_each" {
    run grep -c 'for_each *= ' main.tf
    assert_output "1"
    run grep -c 'count *= ' main.tf
    assert_output "0"
}
