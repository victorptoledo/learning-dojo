from conftest import INSTANCE

from dojo_aws import iam


def test_a_small_server_can_start(decide):
    assert decide("ec2:RunInstances", INSTANCE, {"ec2:InstanceType": "t3.micro"}) == iam.ALLOW
