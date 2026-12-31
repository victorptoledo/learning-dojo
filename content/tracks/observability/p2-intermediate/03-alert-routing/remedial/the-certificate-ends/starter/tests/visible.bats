load /opt/dojo/devops

@test "a page wakes the web team" {
    run rule certificates.rules.yml CertificateEndsNow '"\(.labels.severity) \(.labels.team) \(.for)"'
    assert_output "page web 10m"
}
