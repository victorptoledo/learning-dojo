from dojo_aws import resources, template


def test_the_apex_is_an_alias_to_cloudfront():
    found = [r["Properties"] for r in resources(template("dns-mail.yaml"), "AWS::Route53::RecordSet").values()
             if r["Properties"].get("Name") == {"Ref": "DomainName"} and r["Properties"].get("Type") == "A"]
    assert found, "add an A record for the apex (Name: !Ref DomainName)"
    assert found[0].get("AliasTarget", {}).get("HostedZoneId") == "Z2FDTNDATAQYW2"
