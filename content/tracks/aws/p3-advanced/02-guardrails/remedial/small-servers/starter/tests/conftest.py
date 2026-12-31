import pytest

from dojo_aws import iam

FULL = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": "*", "Resource": "*"}]}
INSTANCE = "arn:aws:ec2:eu-west-1:111122223333:instance/*"


@pytest.fixture
def decide():
    """decide(action, resource, **context): the decision for an administrator of a sandbox account."""
    def ask(action, resource="*", context=None):
        request = iam.Request(principal="arn:aws:iam::111122223333:role/Admin",
                              action=action, resource=resource, context=context or {})
        return iam.evaluate(request, identity=[FULL], scps=[[FULL, iam.load("scp.json")]])
    return ask
