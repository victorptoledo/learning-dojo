# Only Small Servers

Practice for *Organization Guardrails*. In the sandbox accounts everybody is an administrator, and last month somebody
forgot a GPU server for three weeks. Write `scp.json`, a service control policy that works next to `FullAWSAccess`:

| Rule | Detail |
| --- | --- |
| only small servers | deny `ec2:RunInstances` on `arn:aws:ec2:*:*:instance/*` when `ec2:InstanceType` is not like `t3.*` or `t4g.*` |
| no long contracts | deny `ec2:PurchaseReservedInstancesOffering` and `savingsplans:CreateSavingsPlan` on every resource |
| everything else | not touched: no `Allow` statement in this file |

Use `StringNotLike` with a list of two values. It is true when the type is like **none** of them.

Why the instance ARN and not `*`? One `RunInstances` call is checked against several resources: the instance, but also the
image, the subnet, the disk. Only the instance has a type. With `Resource: "*"`, the negated condition would be true for a
subnet, which has no type at all, and the SCP would deny every server.

An SCP never gives rights. It only sets the limit of what the policies in the account can give.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
