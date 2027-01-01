# Hybrid Timeline (C#)

`TimelineService` builds home timelines with **hybrid fan-out**:

- A post by a **normal** author (fewer than `celebrityThreshold` followers when posting) is
  **pushed**: it goes into the inbox of every current follower. Each inbox keeps only the
  newest `inboxSize` posts.
- A post by a **celebrity** (at least `celebrityThreshold` followers when posting) is **not**
  pushed: it is kept in the author's list of pulled posts and merged in at read time.

```csharp
var timelines = new TimelineService(1000, 800, clock);
timelines.Follow("ada", "linus");
var post = timelines.Post("linus");
timelines.Timeline("ada", 20); // [post]
```

## API

| Method | Behaviour |
| --- | --- |
| `TimelineService(celebrityThreshold, inboxSize, clock)` | `clock` is a `TimeProvider`; both at least 1, else `ArgumentException` |
| `Follow(follower, followee)` | idempotent; following yourself throws `ArgumentException` |
| `Unfollow(follower, followee)` | idempotent |
| `Followers(user)` | current number of followers |
| `Post(author)` | creates `Post(Id, Author, At)`: ids are 1, 2, 3, ... and `At` comes from the clock |
| `Timeline(user, limit)` | the newest `limit` posts of the accounts the user **currently** follows |
| `InboxWrites` | how many inbox insertions fan-out has done (the cost of pushing) |

## The timeline

1. Take the user's inbox, **keeping only posts of authors the user still follows** (unfollows
   are applied at read time; nothing is rewritten).
2. Add the pulled posts of every followed author who has any (at most `limit` of the newest of
   each is enough).
3. Sort newest first by `At`, ties by **higher id first**, and return the first `limit`. A
   `limit` of 0 gives an empty list; a negative one throws `ArgumentException`.

A post is either pushed or pulled, never both, so nothing appears twice even when an author
crosses the threshold. Your own posts are not in your home timeline. Following someone does not
backfill: you see their pushed posts from then on (pulled posts appear at once, since they are
read at read time).

> Tip: keep the followers and the followees of each user as
> `Dictionary<string, HashSet<string>>`, the inboxes as `Dictionary<string, Queue<Post>>`
> (dequeue when over `inboxSize`) and the pulled posts as `Dictionary<string, List<Post>>`.
> `OrderByDescending(post => post.At).ThenByDescending(post => post.Id)` sorts the timeline.
