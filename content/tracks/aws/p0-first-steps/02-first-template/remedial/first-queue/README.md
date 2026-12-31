# Your First Queue

Practice for *Your First Template*. The same shape of file, with another resource. Finish `template.yaml`, a stack with one
SQS queue that holds print jobs:

| Rule | Value |
| --- | --- |
| one queue | logical id `PrintJobs`, type `AWS::SQS::Queue` |
| messages wait for at most 4 days | `MessageRetentionPeriod`, in **seconds** |
| a message that a printer has read is hidden for 2 minutes | `VisibilityTimeout`, in seconds |
| encryption with keys that SQS manages | `SqsManagedSseEnabled: true` |
| no fixed name | leave `QueueName` out |
| tag | `project` = `dojo` |
| outputs | `QueueUrl` = `!Ref PrintJobs`, `QueueArn` = `!GetAtt PrintJobs.Arn` |

`!Ref` gives each type's usual identifier: a name for a bucket, the URL for a queue. The table "Return values" on the
documentation page of a resource type says which one.

The dojo checks the file with cfn-lint and reads it with pytest. Nothing is deployed.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
