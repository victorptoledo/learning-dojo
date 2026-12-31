# The Nightly Function

Practice for *Checkpoint 2*. `src/cleanup.py` (given) deletes expired sessions from a table. Finish `template.yaml`, the SAM
template that runs it every night:

| Piece | Rule |
| --- | --- |
| `SessionsTable` | given, do not change it |
| `CleanupFunction` | `AWS::Serverless::Function` with `CodeUri: src/`, `Handler: cleanup.handler`, `Runtime: python3.14`, `Timeout: 60`, `MemorySize: 128` |
| its environment | `TABLE_NAME: !Ref SessionsTable` |
| its rights | one policy, the SAM policy template `DynamoDBCrudPolicy` for this table |
| its trigger | one event of type `ScheduleV2`: every day at 03:15 in the time zone `America/Sao_Paulo` |
| `CleanupLogs` | an `AWS::Logs::LogGroup` named `/aws/lambda/<function name>` that keeps 14 days |

`ScheduleV2` uses EventBridge Scheduler, which knows time zones: `ScheduleExpression: cron(15 3 * * ? *)` and
`ScheduleExpressionTimezone`. An AWS cron has **six** fields (minutes, hours, day of month, month, day of week, year), and
one of the two day fields must be `?`.

Without the log group, Lambda creates one by itself and keeps the logs, and their bill, forever. Name it with
`!Sub "/aws/lambda/${CleanupFunction}"`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
