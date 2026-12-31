import pytest

from dojo_aws import iam, resource, template

BUCKET = "arn:aws:s3:::acme-log-archive"
LOG = f"{BUCKET}/2026/11/02.log"
ROLE = "arn:aws:iam::111122223333:role/"
FULL = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": "*", "Resource": "*"}]}


@pytest.fixture
def rules():
    _, bucket = resource(template("archive.yaml"), "AWS::S3::Bucket")
    return bucket["Properties"].get("LifecycleConfiguration", {}).get("Rules", [])


def values(rules, *path):
    found = []
    for rule in rules:
        for key in path:
            rule = rule.get(key, {}) if isinstance(rule, dict) else {}
        if rule != {}:
            found.append(rule)
    return found


def test_the_rules_are_on_and_cover_the_whole_bucket(rules):
    assert rules and all(rule["Status"] == "Enabled" for rule in rules)
    assert not [rule for rule in rules if rule.get("Prefix") or rule.get("TagFilters")]


def test_logs_expire_after_400_days(rules):
    assert values(rules, "ExpirationInDays") == [400]


def test_old_versions_and_unfinished_uploads_go_early(rules):
    old = values(rules, "NoncurrentVersionExpiration", "NoncurrentDays") + values(
        rules, "NoncurrentVersionExpirationInDays")
    assert old == [7]
    assert values(rules, "AbortIncompleteMultipartUpload", "DaysAfterInitiation") == [3]


def decide(principal, action, resource_arn, identity=(), **context):
    if principal.startswith("arn:"):
        context["aws:PrincipalArn"] = principal
    request = iam.Request(principal=principal, action=action, resource=resource_arn, context=context,
                          resource_account="111122223333")
    return iam.evaluate(request, identity=list(identity), resource_policy=iam.load("bucket-policy.json"))


def test_the_policy_is_well_formed():
    assert iam.validate(iam.load("bucket-policy.json"), "resource") == []


def test_only_the_log_service_of_this_account_writes():
    service = "logging.s3.amazonaws.com"
    assert decide(service, "s3:PutObject", LOG, **{"aws:SourceAccount": "111122223333"}) == iam.ALLOW
    assert decide(service, "s3:PutObject", LOG, **{"aws:SourceAccount": "999988887777"}) != iam.ALLOW
    assert decide(service, "s3:GetObject", LOG, **{"aws:SourceAccount": "111122223333"}) != iam.ALLOW


@pytest.mark.parametrize("action,target", [
    ("s3:DeleteObject", LOG), ("s3:DeleteObjectVersion", LOG), ("s3:PutLifecycleConfiguration", BUCKET)])
def test_an_administrator_cannot_delete_but_the_auditor_can(action, target):
    assert decide(ROLE + "Admin", action, target, [FULL]) == iam.EXPLICIT_DENY
    assert decide(ROLE + "Auditor", action, target, [FULL]) == iam.ALLOW


def test_an_administrator_still_reads():
    assert decide(ROLE + "Admin", "s3:GetObject", LOG, [FULL]) == iam.ALLOW
