import pytest

from dojo_aws import resource, template
from dojo_aws.stack import Stack


@pytest.fixture
def props():
    _, function = resource(template("template.yaml"), "AWS::Serverless::Function")
    return function["Properties"]


def test_the_function_has_the_agreed_size(props):
    assert (props.get("Runtime"), props.get("Timeout"), props.get("MemorySize")) == ("python3.14", 60, 128)


def test_the_function_knows_the_table(props):
    assert props["Environment"]["Variables"] == {"TABLE_NAME": {"Ref": "SessionsTable"}}


def test_the_function_may_use_only_this_table(props):
    policies = props.get("Policies")
    policies = policies if isinstance(policies, list) else [policies]
    assert policies == [{"DynamoDBCrudPolicy": {"TableName": {"Ref": "SessionsTable"}}}]


def test_it_runs_every_night_at_0315_in_sao_paulo(props):
    events = list(props.get("Events", {}).values())
    assert [e.get("Type") for e in events] == ["ScheduleV2"]
    schedule = events[0]["Properties"]
    assert schedule.get("ScheduleExpressionTimezone") == "America/Sao_Paulo"
    assert schedule.get("ScheduleExpression") in (
        "cron(15 3 * * ? *)", "cron(15 3 ? * * *)", "cron(15 3 ? * ? *)")


def test_the_logs_are_kept_for_14_days():
    tpl = template("template.yaml")
    _, group = resource(tpl, "AWS::Logs::LogGroup")
    stack = Stack(tpl)
    name = stack.value(group["Properties"]["LogGroupName"])
    assert name == f"/aws/lambda/{stack.physical_id('CleanupFunction')}"
    assert group["Properties"].get("RetentionInDays") == 14
