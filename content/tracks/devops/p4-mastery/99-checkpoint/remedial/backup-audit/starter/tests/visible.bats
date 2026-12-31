load /opt/dojo/devops

@test "finds the late backup in the example" {
    run bash audit.sh backups.txt
    assert_equal "$status" 1
    assert_output "search: backup is 2000 minutes old, limit 1440
audit: 2 services, 1 problems"
}
