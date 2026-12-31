import pytest

from dojo_aws import resources, template


@pytest.fixture
def alarms():
    found = resources(template("alarms.yaml"), "AWS::CloudWatch::Alarm")
    return {name: alarm["Properties"] for name, alarm in found.items()}


def fires(alarm, value):
    """Whether one data point with this value is bad."""
    limit = float(alarm["Threshold"])
    return {
        "LessThanThreshold": value < limit,
        "LessThanOrEqualToThreshold": value <= limit,
        "GreaterThanThreshold": value > limit,
        "GreaterThanOrEqualToThreshold": value >= limit,
    }[alarm["ComparisonOperator"]]


def test_there_are_two_alarms(alarms):
    assert set(alarms) == {"ImportStopped", "ImportFailing"}


def test_import_stopped_fires_without_invocations(alarms):
    alarm = alarms["ImportStopped"]
    assert (alarm["Namespace"], alarm["MetricName"], alarm["Statistic"]) == ("AWS/Lambda", "Invocations", "Sum")
    assert (int(alarm["Period"]), int(alarm["EvaluationPeriods"])) == (900, 1)
    assert fires(alarm, 0) and not fires(alarm, 1)


def test_import_failing_fires_after_three_bad_periods(alarms):
    alarm = alarms["ImportFailing"]
    assert (alarm["Namespace"], alarm["MetricName"], alarm["Statistic"]) == ("AWS/Lambda", "Errors", "Sum")
    assert int(alarm["Period"]) == 300
    assert int(alarm["EvaluationPeriods"]) == 3
    assert int(alarm.get("DatapointsToAlarm", 3)) == 3
    assert fires(alarm, 1) and not fires(alarm, 0)


def test_no_data_means_nothing_failed(alarms):
    assert alarms["ImportFailing"].get("TreatMissingData") == "notBreaching"


def test_both_watch_the_function_and_call_the_topic(alarms):
    for name in ("ImportStopped", "ImportFailing"):
        alarm = alarms[name]
        assert alarm.get("Dimensions") == [{"Name": "FunctionName", "Value": {"Ref": "FunctionName"}}], name
        assert alarm.get("AlarmActions") == [{"Ref": "OnCallTopic"}], name
        assert alarm.get("OKActions") == [{"Ref": "OnCallTopic"}], name


def test_both_say_what_to_do(alarms):
    for name in ("ImportStopped", "ImportFailing"):
        assert len(alarms[name].get("AlarmDescription", "")) >= 20, name
