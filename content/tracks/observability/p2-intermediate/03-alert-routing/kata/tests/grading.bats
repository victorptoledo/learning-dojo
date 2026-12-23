load /opt/dojo/devops

# route LABEL=VALUE...: the receivers an alert with these labels reaches, joined with commas.
route() {
    amtool config routes test --config.file=alertmanager.yml "$@" | tr ',' '\n' | sed '/^$/d' | sort | paste -sd,
}

am() { yaml alertmanager.yml "$1"; }

# settings MATCHER: grouping and timing of the first top-level route with that matcher.
settings() {
    yaml alertmanager.yml '[.route.routes[] | select(.matchers | map(gsub("[ \"]"; "")) | index($m))][0]' -c --arg m "$1"
}

@test "a payments page reaches the payments on-call and their chat" {
    run route alertname=PayErrors cluster=eu severity=page team=payments
    assert_output "payments-chat,payments-on-call"
}

@test "a page of any other team, or of none, reaches the on-call" {
    run route alertname=SearchSlow severity=page team=search
    assert_output "on-call"
    run route alertname=Lonely severity=page
    assert_output "on-call"
}

@test "tickets go to the queue, whatever the team" {
    run route alertname=CertExpires severity=ticket team=payments
    assert_output "tickets"
}

@test "the dead man's switch goes only to the heartbeat, even as a page" {
    run route alertname=Watchdog
    assert_output "heartbeat"
    run route alertname=Watchdog severity=page team=payments
    assert_output "heartbeat"
}

@test "an alert with unknown labels falls back to the team chat" {
    run route alertname=Odd severity=info team=payments
    assert_output "team-chat"
}

@test "the default grouping and timing" {
    run am '.route | "\(.group_by | sort | join(",")) \(.group_wait) \(.group_interval) \(.repeat_interval)"'
    assert_output "alertname,cluster 30s 5m 4h"
}

@test "pages are quicker, and never held by a time interval" {
    run settings "severity=page"
    assert_output --partial '"group_wait":"10s"'
    assert_output --partial '"repeat_interval":"1h"'
    refute_output --partial "time_intervals"
}

@test "the heartbeat repeats every minute" {
    run settings "alertname=Watchdog"
    assert_output --partial '"group_wait":"0s"'
    assert_output --partial '"group_interval":"1m"'
    assert_output --partial '"repeat_interval":"1m"'
}

@test "tickets group by alert and team, in working hours only" {
    run settings "severity=ticket"
    assert_output --partial '"active_time_intervals":["working-hours"]'
    assert_output --regexp '"group_by":\["(alertname","team|team","alertname)"\]'
}

@test "working hours are Monday to Friday, 9 to 18, in Sao Paulo" {
    run am '.time_intervals[] | select(.name == "working-hours") | .time_intervals[0] | "\(.weekdays | join(",")) \(.times[0].start_time)-\(.times[0].end_time) \(.location)"'
    assert_output "monday:friday 09:00-18:00 America/Sao_Paulo"
}

@test "ClusterDown mutes its own cluster only, and not itself" {
    run am '[.inhibit_rules[] | select(.source_matchers | tostring | contains("ClusterDown"))][0] | "\(.equal | join(",")) \(.target_matchers | tostring)"'
    assert_output --regexp '^cluster '
    assert_output --partial "severity"
    assert_output --regexp 'alertname *(!=|!~).*ClusterDown'
}

@test "a page mutes the tickets of the same service and cluster" {
    run am '[.inhibit_rules[] | select(.source_matchers | tostring | test("severity *= *.*page"))][0] | "\(.equal | sort | join(",")) \(.target_matchers | tostring)"'
    assert_output --regexp '^cluster,service '
    assert_output --partial "ticket"
}
