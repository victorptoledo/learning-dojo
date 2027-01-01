# Hybrid Timeline (Go)

`Service` (package `Timeline`) builds home timelines with **hybrid fan-out**:

- A post by a **normal** author (fewer than `celebrityThreshold` followers when posting) is
  **pushed**: it goes into the inbox of every current follower. Each inbox keeps only the
  newest `inboxSize` posts.
- A post by a **celebrity** (at least `celebrityThreshold` followers when posting) is **not**
  pushed: it is kept in the author's list of pulled posts and merged in at read time.

```go
timelines, err := timeline.NewService(1000, 800, now)
err = timelines.Follow("ada", "linus")
post := timelines.Post("linus")
posts, err := timelines.Timeline("ada", 20) // [post]
```

## API

| Method | Behaviour |
| --- | --- |
| `NewService(celebrityThreshold, inboxSize, now) (*Service, error)` | `now` is a `func() time.Time`; both at least 1, else an error |
| `Follow(follower, followee)` | idempotent; following yourself returns an error |
| `Unfollow(follower, followee)` | idempotent |
| `Followers(user)` | current number of followers |
| `Post(author)` | creates `Post{ID, Author, At}`: ids are 1, 2, 3, ... and `At` comes from the clock |
| `Timeline(user, limit)` | the newest `limit` posts of the accounts the user **currently** follows |
| `InboxWrites()` | how many inbox insertions fan-out has done (the cost of pushing) |

## The timeline

1. Take the user's inbox, **keeping only posts of authors the user still follows** (unfollows
   are applied at read time; nothing is rewritten).
2. Add the pulled posts of every followed author who has any (at most `limit` of the newest of
   each is enough).
3. Sort newest first by `At`, ties by **higher id first**, and return the first `limit`. A
   `limit` of 0 gives an empty list; a negative one returns an error.

A post is either pushed or pulled, never both, so nothing appears twice even when an author
crosses the threshold. Your own posts are not in your home timeline. Following someone does not
backfill: you see their pushed posts from then on (pulled posts appear at once, since they are
read at read time).

> Tip: keep the followers and the followees of each user as `map[string]map[string]bool`, and
> inboxes and pulled posts as `map[string][]Post`. Reading a missing key of a map gives a nil
> map or slice, which you can range over; writing to a nil map panics, so create the inner map
> first. `slices.SortFunc` with `cmp.Or(b.At.Compare(a.At), cmp.Compare(b.ID, a.ID))` sorts the
> timeline.
