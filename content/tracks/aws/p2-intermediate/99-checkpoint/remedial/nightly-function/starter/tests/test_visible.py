from dojo_aws import resource, template


def test_the_function_runs_the_handler():
    name, function = resource(template("template.yaml"), "AWS::Serverless::Function")
    assert name == "CleanupFunction"
    assert function["Properties"].get("Handler") == "cleanup.handler"
    assert function["Properties"].get("CodeUri") == "src/"
