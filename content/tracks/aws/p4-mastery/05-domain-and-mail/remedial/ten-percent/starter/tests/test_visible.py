from dojo_aws import resources, template


def test_the_weights_are_90_and_10():
    records = resources(template("dns.yaml"), "AWS::Route53::RecordSet").values()
    weights = {r["Properties"].get("SetIdentifier"): r["Properties"].get("Weight") for r in records}
    assert (weights.get("old"), weights.get("new")) == (90, 10)
