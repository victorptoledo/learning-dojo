import os
from pathlib import PurePosixPath
from urllib.parse import unquote_plus

import boto3

_dynamodb = None


def table():
    global _dynamodb
    if _dynamodb is None:
        _dynamodb = boto3.resource("dynamodb")
    return _dynamodb.Table(os.environ["TABLE_NAME"])


def handle(event, context):
    indexed = 0
    for record in event["Records"]:
        key = unquote_plus(record["s3"]["object"]["key"])
        if not record["eventName"].startswith("ObjectCreated:") or key.endswith("/"):
            continue
        table().put_item(Item={
            "pk": f"{record['s3']['bucket']['name']}/{key}",
            "size": record["s3"]["object"]["size"],
            "kind": PurePosixPath(key).suffix.removeprefix(".").lower() or "none",
        })
        indexed += 1
    return {"indexed": indexed}
