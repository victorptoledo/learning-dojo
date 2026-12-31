load /opt/dojo/devops

@test "each alert has its time, its labels and a runbook" {
    run yaml certificates.rules.yml '.groups[].rules[] | "\(.alert) \(.for) \(.labels.severity) \(.labels.team) \(.annotations.runbook_url | startswith("https://runbooks.example.com/"))"'
    assert_line "CertificateEndsSoon 1h ticket web true"
    assert_line "CertificateEndsNow 10m page web true"
    assert_line "WebsiteNotChecked 15m ticket web true"
    assert_equal "${#lines[@]}" 3
}
