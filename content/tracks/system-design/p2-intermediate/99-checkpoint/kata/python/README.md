# Hybrid Timeline (Python)

`TimelineService` builds home timelines with **hybrid fan-out**:

- A post by a **normal** author (fewer than `celebrity_threshold` followers when posting) is
  **pushed**: it goes into the inbox of every current follower. Each inbox keeps only the
  newest `inbox_size` posts.
- A post by a **celebrity** (at least `celebrity_threshold` followers when posting) is **not**
  pushed: it is kept in the author's list of pulled posts and merged in at read time.

```python
timelines = TimelineService(1000, 800, now)
timelines.follow("ada", "linus")
post = timelines.post("linus")
timelines.timeline("ada", 20)  # [post]
```

## API

| Method | Behaviour |
| --- | --- |
| `TimelineService(celebrity_threshold, inbox_size, now)` | `now` is a function that returns a `datetime`; both at least 1, else `ValueError` |
| `follow(follower, followee)` | idempotent; following yourself raises `ValueError` |
| `unfollow(follower, followee)` | idempotent |
| `followers(user)` | current number of followers |
| `post(author)` | creates `Post(id, author, at)`: ids are 1, 2, 3, ... and `at` comes from the clock |
| `timeline(user, limit)` | the newest `limit` posts of the accounts the user **currently** follows |
| `inbox_writes()` | how many inbox insertions fan-out has done (the cost of pushing) |

## The timeline

1. Take the user's inbox, **keeping only posts of authors the user still follows** (unfollows
   are applied at read time; nothing is rewritten).
2. Add the pulled posts of every followed author who has any (at most `limit` of the newest of
   each is enough).
3. Sort newest first by `at`, ties by **higher id first**, and return the first `limit`. A
   `limit` of 0 gives an empty list; a negative one raises `ValueError`.

A post is either pushed or pulled, never both, so nothing appears twice even when an author
crosses the threshold. Your own posts are not in your home timeline. Following someone does not
backfill: you see their pushed posts from then on (pulled posts appear at once, since they are
read at read time).

> Tip: keep the followers and the followees of each user in a `defaultdict(set)`, the inboxes
> in a `defaultdict` of `deque(maxlen=inbox_size)`, which drops the oldest post by itself, and
> the pulled posts in a `defaultdict(list)`. Read with `.get(user, ())`: indexing a
> `defaultdict` creates the key.
> `sorted(posts, key=lambda post: (post.at, post.id), reverse=True)` sorts the timeline.
