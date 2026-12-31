"""Deletes the sessions whose `expires_at` (seconds since 1970) is in the past."""

import os
import time

import boto3


def handler(event, context):
    table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
    now = int(time.time())
    deleted = 0
    for item in table.scan()["Items"]:
        if item["expires_at"] < now:
            table.delete_item(Key={"id": item["id"]})
            deleted += 1
    return {"deleted": deleted}
