Write the two proxies the starter declares. Both implement `ImageStore` and take the store
they wrap in the constructor, so they stack in any order.

## `CachingImageStore(inner, capacity)`

- `load(key)`: from the cache when it has the key; otherwise from `inner`, keeping the image
  when there is one. A miss (`Optional.empty()`) is **not** cached: the image may arrive later.
- `save(key, image)`: writes to `inner` (write-through) and keeps the image in the cache.
- At most `capacity` images: when a new one would go over, the **least recently used** one
  (loaded or saved longest ago) leaves. A capacity below 1 is an `IllegalArgumentException`.

## `GuardedImageStore(inner, user)`

- An anonymous visitor (`signedIn` false) may load only keys that start with `public/`;
  anything else throws `AccessDeniedException("NAME may not load KEY")`.
- Only signed-in users save; otherwise `AccessDeniedException("NAME may not save KEY")`.
- A denied call never reaches `inner`.

> [!TIP]
> `LinkedHashMap` with `accessOrder = true` and `removeEldestEntry` is an LRU cache in a few
> lines.
