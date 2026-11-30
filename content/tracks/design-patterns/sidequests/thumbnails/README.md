# Sidequest: Thumbnail service

A photo site shows thumbnails everywhere. The image store is slow and remote, private photos
must stay private, every format resizes a little differently, and the page code should not
care about any of that. Three stages, three patterns of the Fundamentals phase that the other
katas only mention:

1. **Proxies:** a caching proxy (LRU) and a protection proxy, both `ImageStore`s, so they wrap
   the real store and each other without anyone noticing.
2. **A factory:** `Resizers.forFormat` gives the right resizer for `png`, `jpeg` or `webp`,
   one shared instance each, and refuses the rest.
3. **A facade:** `Thumbnails.thumbnail(key, size)` reads as the user, resizes, keeps the result
   and returns its key: one call instead of the whole wiring.

How it is checked:

- The starter declares the contract types (`Image`, `User`, `ImageStore`,
  `AccessDeniedException`) and the classes to write. The tests pass fake stores that record
  every call, so they see which calls reach the slow store and which never do.
- Plain Java 25. The names, the messages and the sizes are the contract.

When you are done, `[A]` copies a review prompt: ask an AI where a decorator ends and a
proxy begins, using your two proxies as the example.
