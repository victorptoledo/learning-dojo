load /opt/dojo/devops

@test "one play for web, run as root" {
    run yaml site.yml '"\(length) \(.[0].hosts) \(.[0].become)"'
    assert_output "1 web true"
}
