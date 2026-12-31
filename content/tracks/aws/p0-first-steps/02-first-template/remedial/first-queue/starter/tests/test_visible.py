from dojo_aws import resource, template


def test_the_queue_is_encrypted():
    name, queue = resource(template("template.yaml"), "AWS::SQS::Queue")
    assert name == "PrintJobs"
    assert queue.get("Properties", {}).get("SqsManagedSseEnabled") is True
