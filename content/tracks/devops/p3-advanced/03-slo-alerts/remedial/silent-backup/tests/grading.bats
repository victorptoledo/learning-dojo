load /opt/dojo/devops

@test "the alert reads the recorded age" {
    run rule backup.rules.yml BackupTooOld '.expr'
    assert_output --partial "job:backup_age_seconds:max"
}

@test "the alerts wait 10 and 30 minutes" {
    run rule backup.rules.yml BackupTooOld '.for'
    assert_output "10m"
    run rule backup.rules.yml BackupMetricMissing '.for'
    assert_output "30m"
}
