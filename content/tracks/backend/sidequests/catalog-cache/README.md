# Sidequest: Catalogue cache

"Add a cache" takes one line on a whiteboard. In code it brings the classic bugs: an old price
that comes back after an update, a missing product that hits the database on every request,
a page that sends one query per product, and a popular page that expires and sends a thousand requests to the database in the same
second. You write `CatalogCache.java`, in front of a slow `ProductStore`, in four stages:

1. **Cache-aside:** read through the cache, entries that expire, missing products cached
   briefly, and a least recently used limit.
2. **Writes:** updates and invalidations that are safe from other threads, including a reader
   that loaded the old price just before the update.
3. **Stampedes:** concurrent misses share one load, and an expired entry is served for a little
   longer while a single refresh runs in the background.
4. **Pages:** `getMany` for a page of products, whose misses load in one round trip instead
   of one query each.

How it is checked:

- The starter declares `Product`, `ProductStore`, `Stats` and `CatalogCache`'s constructor,
  which takes the store, a `Clock` and a capacity. The tests move the clock by hand and use a
  store that records every call and can hold a load open, so they see which requests reach it.
- From stage 2 on the tests call the cache from several threads at once.
- Plain Java 25, no libraries. `src/test` is yours.

When you are done, `[A]` copies a review prompt: ask an AI what changes when this cache moves
to Redis shared by ten servers, and which of your guarantees survive.
