import pytest

from dojo_aws import guard

QUEUE = "  {}:\n    Type: AWS::SQS::Queue\n    Properties: {}\n"
GROUP = "  {}:\n    Type: AWS::Logs::LogGroup\n    Properties: {}\n"
TOPIC = "  Topic:\n    Type: AWS::SNS::Topic\n    Properties: { TopicName: news }\n"
GOOD_QUEUE = QUEUE.format("Good", "{ SqsManagedSseEnabled: true }")
GOOD_GROUP = GROUP.format("Fine", "{ RetentionInDays: 14 }")


@pytest.fixture
def check(tmp_path):
    def run(*resources):
        path = tmp_path / "template.yaml"
        path.write_text("Resources:\n" + "".join(resources), encoding="utf-8")
        return guard("house.guard", path)
    return run


def rules(failures):
    return sorted({failure.split(":")[0] for failure in failures})


def test_a_queue_without_any_encryption_setting_fails(check):
    assert rules(check(QUEUE.format("Jobs", "{ VisibilityTimeout: 30 }"))) == ["queues_are_encrypted"]


def test_every_queue_is_checked(check):
    assert rules(check(GOOD_QUEUE, QUEUE.format("Jobs", "{ SqsManagedSseEnabled: false }"))) == [
        "queues_are_encrypted"]


def test_a_customer_key_is_enough(check):
    assert check(QUEUE.format("Jobs", "{ SqsManagedSseEnabled: false, KmsMasterKeyId: alias/a }")) == []


@pytest.mark.parametrize("props", ["{ LogGroupName: app }", "{ RetentionInDays: 120 }"])
def test_logs_without_a_short_retention_fail(check, props):
    assert rules(check(GOOD_GROUP, GROUP.format("App", props))) == ["logs_expire"]


def test_90_days_are_fine(check):
    assert check(GROUP.format("App", "{ RetentionInDays: 90 }")) == []


def test_each_rule_skips_what_it_does_not_know(check):
    assert check(TOPIC) == []
    assert rules(check(GROUP.format("App", "{ RetentionInDays: 120 }"))) == ["logs_expire"]


def test_failures_have_a_message(check):
    failures = check(QUEUE.format("Jobs", "{ SqsManagedSseEnabled: false }"))
    assert failures and all("Check was not compliant" not in f for f in failures)
