from dojo_aws import resource, template


def test_logs_get_cheaper_with_time():
    _, bucket = resource(template("archive.yaml"), "AWS::S3::Bucket")
    rules = bucket["Properties"].get("LifecycleConfiguration", {}).get("Rules", [])
    moves = {t["StorageClass"]: t["TransitionInDays"] for r in rules for t in r.get("Transitions", [])}
    assert moves == {"STANDARD_IA": 30, "GLACIER_IR": 90}
