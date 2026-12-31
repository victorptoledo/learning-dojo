# From the Topic to the Queue

Practice for *Checkpoint 4*. The shop announces every order on the topic `OrderPlaced`. The queue `StockQueue` should get a
copy for the stock team. The review found three problems in `events.yaml`:

| Finding | Fix |
| --- | --- |
| messages never arrive: the queue refuses the topic | an `AWS::SQS::QueuePolicy` on `StockQueue`: the service `sns.amazonaws.com` may `sqs:SendMessage` to the queue's ARN, only when `aws:SourceArn` is the topic (`ArnEquals`) |
| a bad message comes back forever | a queue `StockDeadLetters` that keeps messages for 14 days, and a `RedrivePolicy` on `StockQueue` after **3** attempts |
| the stock team also gets test orders | a `FilterPolicy` on the subscription: only messages with the attribute `environment` equal to `prod` |

Also send the plain message, without the envelope that SNS puts around it: `RawMessageDelivery: true`.

The subscription alone is not enough. It says where the topic sends. The queue policy says who may write to the queue, and
without a policy only this account's own identities can. SNS does not report an error to the publisher, so this mistake is
silent.

Why the condition? `sns.amazonaws.com` is the whole SNS service, for all AWS customers. Without `aws:SourceArn`, any
topic in the world could write to your queue.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
