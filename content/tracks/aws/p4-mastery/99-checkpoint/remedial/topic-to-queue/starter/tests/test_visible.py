from dojo_aws import resource, template


def test_the_stock_team_gets_only_prod_orders():
    _, subscription = resource(template("events.yaml"), "AWS::SNS::Subscription")
    assert subscription["Properties"].get("FilterPolicy") == {"environment": ["prod"]}
