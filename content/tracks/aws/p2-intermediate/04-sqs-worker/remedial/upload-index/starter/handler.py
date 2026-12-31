import os

import boto3

_dynamodb = None


def table():
    global _dynamodb
    if _dynamodb is None:
        _dynamodb = boto3.resource("dynamodb")
    return _dynamodb.Table(os.environ["TABLE_NAME"])


def handle(event, context):
    raise NotImplementedError("todo: index every new object of the event")
