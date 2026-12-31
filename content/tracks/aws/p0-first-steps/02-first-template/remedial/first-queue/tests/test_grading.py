import pytest

from dojo_aws import getatt, outputs, ref, resource, template


@pytest.fixture
def props():
    _, queue = resource(template("template.yaml"), "AWS::SQS::Queue")
    return queue.get("Properties", {})


def test_messages_wait_for_4_days(props):
    assert int(props.get("MessageRetentionPeriod", 0)) == 4 * 24 * 3600


def test_a_read_message_is_hidden_for_2_minutes(props):
    assert int(props.get("VisibilityTimeout", 0)) == 120


def test_the_queue_has_a_tag_and_no_fixed_name(props):
    assert {"Key": "project", "Value": "dojo"} in props.get("Tags", [])
    assert "QueueName" not in props, "let CloudFormation choose the name"


def test_the_outputs():
    found = outputs(template("template.yaml"))
    assert ref(found.get("QueueUrl", {}).get("Value")) == "PrintJobs"
    assert getatt(found.get("QueueArn", {}).get("Value")) == ("PrintJobs", "Arn")
