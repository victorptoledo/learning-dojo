# The Log Archive

Practice for *Checkpoint 3*. The bucket `LogArchive` keeps access logs for auditors. It costs more every month, and any
administrator can delete a log. Fix `archive.yaml` and `bucket-policy.json`.

**The lifecycle** (`LifecycleConfiguration` in `archive.yaml`, rules with `Status: Enabled` for the whole bucket)

| Rule |
| --- |
| after 30 days a log moves to `STANDARD_IA`, and after 90 days to `GLACIER_IR` |
| after 400 days it expires |
| an old version that a newer one replaced expires after 7 days |
| the parts of an upload that never finished are removed after 3 days |

**The policy** (`bucket-policy.json`, for the bucket `acme-log-archive`)

| Rule |
| --- |
| the service `logging.s3.amazonaws.com` may `s3:PutObject` on the objects, only when `aws:SourceAccount` is `111122223333` |
| `s3:DeleteObject`, `s3:DeleteObjectVersion` and `s3:PutLifecycleConfiguration` are **denied** to every principal whose `aws:PrincipalArn` is not `arn:aws:iam::111122223333:role/Auditor` |

`DeleteObject` acts on objects (`.../*`) and `PutLifecycleConfiguration` on the bucket, so the deny names both ARNs. It
covers the lifecycle because "expire everything after 1 day" is also a way to delete.

A bucket policy with a `Deny` beats every `Allow`, the administrator's included. Lifecycle expiration still works: S3 does
it itself, and it is not a request by a principal.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
