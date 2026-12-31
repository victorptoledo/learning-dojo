import pytest

from dojo_aws import iam

BUCKET = "arn:aws:s3:::acme-home"


def decide(user, action, resource, **context):
    request = iam.Request(
        principal=f"arn:aws:iam::111122223333:user/{user}",
        action=action,
        resource=resource,
        context={"aws:username": user, **context},
    )
    return iam.evaluate(request, identity=[iam.load("policy.json")])


def test_the_policy_is_well_formed():
    assert iam.validate(iam.load("policy.json")) == []


@pytest.mark.parametrize("user", ["ana", "ben", "anabel"])
@pytest.mark.parametrize("action", ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"])
def test_users_work_in_their_own_folder(user, action):
    assert decide(user, action, f"{BUCKET}/home/{user}/2026/a.txt") == iam.ALLOW


def test_users_list_their_own_folder():
    assert decide("ana", "s3:ListBucket", BUCKET, **{"s3:prefix": "home/ana/2026/"}) == iam.ALLOW


@pytest.mark.parametrize("prefix", ["home/ben/", "home/", "home/anabel/", None])
def test_users_list_nothing_else(prefix):
    context = {} if prefix is None else {"s3:prefix": prefix}
    assert decide("ana", "s3:ListBucket", BUCKET, **context) != iam.ALLOW


@pytest.mark.parametrize("key", ["home/anabel/a.txt", "home/ben/a.txt", "payroll/ana/a.txt"])
def test_a_similar_name_is_another_folder(key):
    assert decide("ana", "s3:PutObject", f"{BUCKET}/{key}") != iam.ALLOW


@pytest.mark.parametrize("action,resource", [
    ("s3:PutObjectAcl", f"{BUCKET}/home/ana/a.txt"),
    ("s3:DeleteBucket", BUCKET),
    ("s3:GetObject", "arn:aws:s3:::acme-payroll/home/ana/a.txt"),
    ("dynamodb:GetItem", "arn:aws:dynamodb:eu-west-1:111122223333:table/Users"),
])
def test_nothing_else_is_allowed(action, resource):
    assert decide("ana", action, resource) != iam.ALLOW


def test_no_action_has_a_wildcard():
    actions = [a for s in iam.statements(iam.load("policy.json")) for a in iam.as_list(s.get("Action"))]
    assert not [a for a in actions if "*" in a]
