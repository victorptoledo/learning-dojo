import pytest
from conftest import INSTANCE

from dojo_aws import iam


@pytest.mark.parametrize("size", ["t3.large", "t4g.nano"])
def test_small_families_are_allowed(decide, size):
    assert decide("ec2:RunInstances", INSTANCE, {"ec2:InstanceType": size}) == iam.ALLOW


@pytest.mark.parametrize("size", ["p5.48xlarge", "m7i.large", "t2.micro", "t3a.small"])
def test_other_families_are_denied(decide, size):
    assert decide("ec2:RunInstances", INSTANCE, {"ec2:InstanceType": size}) == iam.EXPLICIT_DENY


@pytest.mark.parametrize("resource", [
    "arn:aws:ec2:eu-west-1::image/ami-1", "arn:aws:ec2:eu-west-1:111122223333:subnet/subnet-1",
    "arn:aws:ec2:eu-west-1:111122223333:volume/*"])
def test_the_other_resources_of_the_call_are_allowed(decide, resource):
    assert decide("ec2:RunInstances", resource) == iam.ALLOW


@pytest.mark.parametrize("action", ["ec2:PurchaseReservedInstancesOffering", "savingsplans:CreateSavingsPlan"])
def test_long_contracts_are_denied(decide, action):
    assert decide(action) == iam.EXPLICIT_DENY


@pytest.mark.parametrize("action", ["ec2:TerminateInstances", "s3:CreateBucket", "savingsplans:DescribeSavingsPlans"])
def test_the_rest_is_not_touched(decide, action):
    assert decide(action) == iam.ALLOW


def test_the_scp_only_denies():
    scp = iam.load("scp.json")
    assert iam.validate(scp) == []
    assert {s["Effect"] for s in iam.statements(scp)} == {"Deny"}
