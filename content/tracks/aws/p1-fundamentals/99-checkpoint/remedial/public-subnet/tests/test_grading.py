import pytest

from dojo_aws import ref, resource, resources, template


@pytest.fixture
def tpl():
    return template("network.yaml")


def test_one_route_sends_everything_to_the_gateway(tpl):
    gateway, _ = resource(tpl, "AWS::EC2::InternetGateway")
    table, found = resource(tpl, "AWS::EC2::RouteTable")
    _, route = resource(tpl, "AWS::EC2::Route")
    assert ref(found["Properties"]["VpcId"]) == "Vpc"
    assert ref(route["Properties"]["RouteTableId"]) == table
    assert route["Properties"].get("DestinationCidrBlock") == "0.0.0.0/0"
    assert ref(route["Properties"].get("GatewayId")) == gateway


def test_the_route_waits_for_the_attachment(tpl):
    attachment, _ = resource(tpl, "AWS::EC2::VPCGatewayAttachment")
    _, route = resource(tpl, "AWS::EC2::Route")
    waits = route.get("DependsOn", [])
    assert attachment in ([waits] if isinstance(waits, str) else waits)


def test_only_the_web_subnet_uses_the_table(tpl):
    table, _ = resource(tpl, "AWS::EC2::RouteTable")
    _, association = resource(tpl, "AWS::EC2::SubnetRouteTableAssociation")
    assert ref(association["Properties"]["SubnetId"]) == "WebSubnet"
    assert ref(association["Properties"]["RouteTableId"]) == table


def test_only_the_web_subnet_hands_out_public_addresses(tpl):
    subnets = resources(tpl, "AWS::EC2::Subnet")
    assert subnets["WebSubnet"]["Properties"].get("MapPublicIpOnLaunch") is True
    assert not subnets["DataSubnet"]["Properties"].get("MapPublicIpOnLaunch")


def test_the_security_group_opens_only_443(tpl):
    rules = tpl["Resources"]["WebSecurityGroup"]["Properties"]["SecurityGroupIngress"]
    assert [(r["IpProtocol"], int(r["FromPort"]), int(r["ToPort"]), r.get("CidrIp")) for r in rules] == [
        ("tcp", 443, 443, "0.0.0.0/0")]
