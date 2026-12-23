load /opt/dojo/devops

board=dashboards/orders.json

# panel TEXT FILTER: a jq filter over the one panel whose expression contains TEXT.
panel() {
    jq -r --arg text "$1" "[.panels[] | select([.targets[].expr] | join(\" \") | contains(\$text))] | if length == 1 then .[0] | $2 else \"\(length) panels read \(\$text)\" end" "$board"
}

@test "OrdersFailing keeps firing for 5 minutes" {
    run rule orders.rules.yml OrdersFailing '"\(.for) \(.keep_firing_for)"'
    assert_output "5m 5m"
}

@test "each panel has its type, unit and row" {
    run panel job:orders_failed_per_processed:ratio_rate5m '"\(.type) \(.fieldConfig.defaults.unit) \(.gridPos.y == 0)"'
    assert_output "stat percentunit true"
    run panel orders_oldest_message_age_seconds '"\(.type) \(.fieldConfig.defaults.unit) \(.gridPos.y == 0)"'
    assert_output "stat s true"
    run panel job:orders_processed:rate5m '"\(.type) \(.fieldConfig.defaults.unit) \(.gridPos.y > 0)"'
    assert_output "timeseries ops true"
    run panel job:order_duration_seconds:p95_5m '"\(.type) \(.fieldConfig.defaults.unit) \(.gridPos.y > 0)"'
    assert_output "timeseries s true"
}

@test "the thresholds are where the alerts fire" {
    run panel job:orders_failed_per_processed:ratio_rate5m '[.fieldConfig.defaults.thresholds.steps[] | select(.color == "red") | .value] | join(",")'
    assert_output "0.05"
    run panel orders_oldest_message_age_seconds '[.fieldConfig.defaults.thresholds.steps[] | select(.color == "red") | .value] | join(",")'
    assert_output "600"
}

@test "the panels fit the grid and do not overlap" {
    run jq -r '[.panels[].gridPos] as $p
        | [$p[] | select(.x < 0 or .w < 1 or .h < 1 or .x + .w > 24) | "outside the grid"]
        + [range($p | length) as $i | range($i + 1; $p | length) as $j | $p[$i] as $a | $p[$j] as $b
           | select($a.x < $b.x + $b.w and $b.x < $a.x + $a.w and $a.y < $b.y + $b.h and $b.y < $a.y + $a.h)
           | "panels \($i) and \($j) overlap"] | .[]' "$board"
    assert_success
    assert_output ""
}

@test "the titles are for people" {
    run jq -r '.panels[] | select((.title // "") | (contains("_") or (contains(" ") | not))) | "title: \(.title)"' "$board"
    assert_success
    assert_output ""
}

@test "deploys are marked, and the address and data source stay" {
    run jq -r '[.annotations.list[]? | select(.name == "Deploys" and (.expr // "" | contains("app_build_timestamp_seconds")))] | length' "$board"
    assert_output "1"
    run jq -r '"\(.uid) \(.templating.list[0].name) \([.panels[].datasource.uid] | unique | join(","))"' "$board"
    assert_output 'orders-worker datasource ${datasource}'
}
