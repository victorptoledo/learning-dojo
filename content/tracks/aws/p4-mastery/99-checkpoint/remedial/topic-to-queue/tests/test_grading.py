import pytest

from dojo_aws import iam, template
from dojo_aws.stack import Stack


@pytest.fixture
def stack():
    return Stack(template("events.yaml"))


def props(stack, name):
    return stack.value(stack.props(name))


@pytest.fixture
def decide(stack):
    policies = [stack.value(p["Properties"]) for p in stack.resources_of("AWS::SQS::QueuePolicy").values()]
    assert len(policies) == 1, "write one AWS::SQS::QueuePolicy"
    assert policies[0]["Queues"] == [stack.ref("StockQueue")]
    document = policies[0]["PolicyDocument"]
    assert iam.validate(document, "resource") == []

    def ask(principal, action, source=None, queue="StockQueue"):
        request = iam.Request(principal=principal, action=action, resource=stack.attribute(queue, "Arn"),
                              context={"aws:SourceArn": source} if source else {})
        return iam.evaluate(request, resource_policy=document)
    return ask


def test_the_topic_may_write_to_the_queue(stack, decide):
    assert decide("sns.amazonaws.com", "sqs:SendMessage", stack.ref("OrderPlaced")) == iam.ALLOW


def test_another_topic_may_not(decide):
    assert decide("sns.amazonaws.com", "sqs:SendMessage", "arn:aws:sns:eu-west-1:999988887777:evil") != iam.ALLOW
    assert decide("sns.amazonaws.com", "sqs:SendMessage") != iam.ALLOW


def test_the_policy_gives_nothing_else(stack, decide):
    topic = stack.ref("OrderPlaced")
    assert decide("sns.amazonaws.com", "sqs:ReceiveMessage", topic) != iam.ALLOW
    assert decide("events.amazonaws.com", "sqs:SendMessage", topic) != iam.ALLOW
    assert decide("arn:aws:iam::999988887777:role/x", "sqs:SendMessage", topic) != iam.ALLOW


def test_a_bad_message_goes_to_the_dead_letter_queue(stack):
    redrive = props(stack, "StockQueue")["RedrivePolicy"]
    assert redrive["deadLetterTargetArn"] == stack.attribute("StockDeadLetters", "Arn")
    assert int(redrive["maxReceiveCount"]) == 3
    assert int(props(stack, "StockDeadLetters")["MessageRetentionPeriod"]) == 14 * 24 * 3600


def test_the_message_arrives_without_an_envelope(stack):
    subscription = props(stack, "StockSubscription")
    assert subscription.get("RawMessageDelivery") is True
    assert subscription["Endpoint"] == stack.attribute("StockQueue", "Arn")
    assert subscription["TopicArn"] == stack.ref("OrderPlaced")


def test_both_queues_are_encrypted(stack):
    for name in ("StockQueue", "StockDeadLetters"):
        assert props(stack, name).get("SqsManagedSseEnabled") is True, name
