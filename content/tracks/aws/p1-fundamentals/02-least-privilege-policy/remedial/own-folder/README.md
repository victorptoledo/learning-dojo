# Everybody Has a Folder

Practice for *Least Privilege*. The bucket `acme-home` has one folder per employee: `home/ana/`, `home/ben/`, and so on.
Write **one** policy, `policy.json`, that is attached to every user and gives each one only their own folder.

| A user may... | Action | Resource |
| --- | --- | --- |
| read, write and delete files in their folder | `s3:GetObject`, `s3:PutObject`, `s3:DeleteObject` | the objects under `home/<user name>/` |
| list their folder | `s3:ListBucket` | the bucket, only when `s3:prefix` starts with `home/<user name>/` |

Nothing else, and no wildcard in an action.

The policy variable `${aws:username}` becomes the name of the user who makes the request, so you write no names. It works in
`Resource` and in condition values. Keep `"Version": "2012-10-17"`: with the older version, the variable is just text.

Two details that catch people:

- An object's ARN is `arn:aws:s3:::BUCKET/KEY`; the bucket's ARN has no `/`. `ListBucket` acts on the bucket.
- With `home/${aws:username}*`, without the last `/`, Ana could also open `home/anabel/`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
