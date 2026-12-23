load /opt/dojo/devops

@test "the dashboard is valid JSON with four panels" {
    run jq '.panels | length' dashboards/orders.json
    assert_output "4"
}
