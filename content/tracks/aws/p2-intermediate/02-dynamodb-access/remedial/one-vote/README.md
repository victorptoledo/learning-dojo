# One Vote Each

Practice for *DynamoDB Access Patterns*. A poll where everybody votes once. The table `Votes` has the key `pk` and `sk`
(both strings) and two kinds of items:

| Item | `pk` | `sk` | Other attribute |
| --- | --- | --- | --- |
| one vote | `POLL#<poll>` | `VOTER#<voter>` | `option` |
| the count of one option | `POLL#<poll>` | `COUNT#<option>` | `votes`, a number |

Write the two functions of `votes.py`. The client is a boto3 `client("dynamodb")`:

- `vote(client, poll, voter, option)` stores the vote, adds 1 to the count of the option, and returns `True`. If this person
  has already voted in this poll, for any option, it changes nothing and returns `False`.
- `results(client, poll)` returns a dict from each option to its votes, for example `{"pizza": 2, "soup": 1}`. It reads
  **only** the count items: one `query` with `begins_with(sk, ...)`.

In `vote`:

1. `put_item` with `ConditionExpression="attribute_not_exists(pk)"`. A second vote raises
   `client.exceptions.ConditionalCheckFailedException`. Do not read first: two requests at the same moment would both see
   "no vote".
2. `update_item` with `UpdateExpression="ADD votes :one"`. It creates the item when it is missing, and two updates at the
   same moment both count.

`votes` and `option` are fine in expressions, but the client wants typed values: `{"S": "text"}` and `{"N": "1"}`. In a real
poll both writes would go into one `transact_write_items`, as in the parent kata.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
