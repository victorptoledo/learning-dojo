load /opt/dojo/devops

@test "it runs every Monday at 06:30 UTC" {
    run wf links.yml '[.on.schedule[]?.cron] | join(",")'
    assert_output --regexp '^30 0?6 \* \* (1|MON|mon)$'
}
