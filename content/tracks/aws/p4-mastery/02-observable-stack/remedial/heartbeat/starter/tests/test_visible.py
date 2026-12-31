from dojo_aws import resources, template


def test_silence_fires_the_first_alarm():
    alarms = resources(template("alarms.yaml"), "AWS::CloudWatch::Alarm")
    assert alarms["ImportStopped"]["Properties"].get("TreatMissingData") == "breaching"
