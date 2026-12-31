TABLE = "Votes"


def vote(client, poll: str, voter: str, option: str) -> bool:
    try:
        client.put_item(
            TableName=TABLE,
            Item={"pk": {"S": f"POLL#{poll}"}, "sk": {"S": f"VOTER#{voter}"}, "option": {"S": option}},
            ConditionExpression="attribute_not_exists(pk)",
        )
    except client.exceptions.ConditionalCheckFailedException:
        return False
    client.update_item(
        TableName=TABLE,
        Key={"pk": {"S": f"POLL#{poll}"}, "sk": {"S": f"COUNT#{option}"}},
        UpdateExpression="ADD votes :one",
        ExpressionAttributeValues={":one": {"N": "1"}},
    )
    return True


def results(client, poll: str) -> dict[str, int]:
    found = client.query(
        TableName=TABLE,
        KeyConditionExpression="pk = :pk AND begins_with(sk, :count)",
        ExpressionAttributeValues={":pk": {"S": f"POLL#{poll}"}, ":count": {"S": "COUNT#"}},
    )
    return {item["sk"]["S"].removeprefix("COUNT#"): int(item["votes"]["N"]) for item in found["Items"]}
