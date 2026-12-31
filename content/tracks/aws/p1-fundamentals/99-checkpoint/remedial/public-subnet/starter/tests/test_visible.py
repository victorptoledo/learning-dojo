from dojo_aws import resource, template


def test_the_gateway_is_attached_to_the_vpc():
    tpl = template("network.yaml")
    gateway, _ = resource(tpl, "AWS::EC2::InternetGateway")
    _, attachment = resource(tpl, "AWS::EC2::VPCGatewayAttachment")
    assert attachment["Properties"] == {"VpcId": {"Ref": "Vpc"}, "InternetGatewayId": {"Ref": gateway}}
