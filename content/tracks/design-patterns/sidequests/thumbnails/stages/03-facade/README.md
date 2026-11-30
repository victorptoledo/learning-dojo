Add `Thumbnails(ImageStore store, User user)` with `String thumbnail(String key, int maxSize)`.

The constructor wires the stack once: a `CachingImageStore` (capacity 64) in front of `store`,
and a `GuardedImageStore` for `user` in front of that cache. Then `thumbnail`:

1. loads the source **through the guard**, so a private image throws `AccessDeniedException`
   for an anonymous visitor before anything else happens; a missing source is
   `IllegalArgumentException("no image KEY")`;
2. names the thumbnail `thumbs/MAXSIZE/KEY` and, when the store already has it (from this run
   or an earlier one), returns that key;
3. otherwise resizes the source with `Resizers.forFormat(source.format())`, saves the result
   through the cache (thumbnails are the service's own files, so even an anonymous visitor's
   request may write them) and returns the key.

The source is read once per key: the second thumbnail of the same image comes from the cache.

> [!TIP]
> The facade owns the wiring and nothing else: every rule already lives in the proxies and
> the factory.
