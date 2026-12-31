# The Upload Index

Practice for *An Idempotent SQS Worker*. This function runs when files arrive in a bucket. S3 calls it with an event like
this one (shortened):

```json
{ "Records": [ { "eventName": "ObjectCreated:Put",
                 "s3": { "bucket": { "name": "scans" }, "object": { "key": "2026/my+scan+%281%29.pdf", "size": 1834 } } } ] }
```

Write `handle(event, context)` in `handler.py`. For every record:

- decode the key: S3 sends it encoded like a web form, so this file is called `2026/my scan (1).pdf`
  (`urllib.parse.unquote_plus`);
- put one item in the table named by the environment variable `TABLE_NAME`, with `pk` = `<bucket>/<key>` (the decoded key),
  `size` (a number) and `kind`: the file's extension in lower case, without the dot, or `none`;
- skip records whose `eventName` does not start with `ObjectCreated:`, and skip empty "folder" objects, whose key ends
  with `/`.

It returns `{"indexed": n}`, where `n` counts the items written.

What if S3 sends the same event twice? It may. The item has the same `pk`, so the second `put_item` writes the same thing
again and nothing breaks. An operation like this is idempotent without any extra work.

`table()` is given: it creates the client once and reuses it in warm invocations.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
