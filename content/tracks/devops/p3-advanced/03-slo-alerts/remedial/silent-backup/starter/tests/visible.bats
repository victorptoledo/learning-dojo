load /opt/dojo/devops

@test "both alerts exist, in the group backup-alerts" {
    run yaml backup.rules.yml '[.groups[] | select(.name == "backup-alerts") | .rules[].alert] | sort | join(",")'
    assert_output "BackupMetricMissing,BackupTooOld"
}
