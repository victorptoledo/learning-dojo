# No News Is Bad News

Practice for *An Observable, Cost-Aware Stack*. The function `ImportFunction` runs every 5 minutes. When it stops being
called, there are no errors, no logs and no data points. Add two alarms to `alarms.yaml`; the topic and the parameter
`FunctionName` are given.

| Alarm | Metric | Fires when | With missing data |
| --- | --- | --- | --- |
| `ImportStopped` | `AWS/Lambda` `Invocations`, `Sum` over 900 s | it is below 1, once | `breaching`: silence **is** the problem |
| `ImportFailing` | `AWS/Lambda` `Errors`, `Sum` over 300 s | it is above 0 in **3 of 3** periods | `notBreaching`: no data means nothing failed |

For both:

- the dimension `FunctionName` with `!Ref FunctionName`;
- `AlarmActions` and `OKActions` are the topic, so that people also hear when it is over;
- an `AlarmDescription` with at least 20 characters that says what to do. Somebody reads it at 3 AM.

`EvaluationPeriods` is how many periods CloudWatch looks at. `DatapointsToAlarm` is how many of them must be bad.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
