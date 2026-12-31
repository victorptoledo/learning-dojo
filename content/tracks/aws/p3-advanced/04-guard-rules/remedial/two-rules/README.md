# Two House Rules

Practice for *Policy as Code*. Write two rules in `house.guard`, for every CloudFormation template of the company:

| Rule | A template passes when... |
| --- | --- |
| `queues_are_encrypted` | every `AWS::SQS::Queue` has `SqsManagedSseEnabled: true` **or** a `KmsMasterKeyId` |
| `logs_expire` | every `AWS::Logs::LogGroup` has a `RetentionInDays`, and it is 90 or less |

Each rule skips a template without its resource type, and each clause explains itself with a `<<message>>`.

The shape of a rule, for another resource type:

```text
let topics = Resources.*[ Type == 'AWS::SNS::Topic' ]

rule topics_have_a_name when %topics !empty {
    %topics.Properties {
        TopicName exists
        <<Give the topic a name>>
    }
}
```

Two clauses on two lines mean "and". For "or", write `or` between them: `A == true or B exists`.

`tests/fixtures/` has a template that passes and one that breaks both rules. The hidden tests use more. Try it, with
cfn-guard installed: `cfn-guard validate --rules house.guard --data tests/fixtures`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
