"""A fresh Uploads table in moto, and events like the ones S3 sends."""

from urllib.parse import quote_plus

import boto3
import pytest
from moto import mock_aws


@pytest.fixture
def items(monkeypatch):
    """Call it to get the table's items by pk."""
    monkeypatch.setenv("TABLE_NAME", "Uploads")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "eu-west-1")
    with mock_aws():
        dynamodb = boto3.resource("dynamodb", region_name="eu-west-1")
        found = dynamodb.create_table(
            TableName="Uploads",
            BillingMode="PAY_PER_REQUEST",
            KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "pk", "AttributeType": "S"}],
        )
        import handler

        monkeypatch.setattr(handler, "_dynamodb", None)
        yield lambda: {item["pk"]: item for item in found.scan()["Items"]}


def record(key, size=10, bucket="scans", name="ObjectCreated:Put"):
    return {"eventName": name,
            "s3": {"bucket": {"name": bucket}, "object": {"key": quote_plus(key, safe="/"), "size": size}}}


def event(*records):
    return {"Records": list(records)}
