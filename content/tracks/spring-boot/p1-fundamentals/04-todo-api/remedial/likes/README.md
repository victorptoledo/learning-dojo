# Likes

Practice for *Todo API*. People can like the pages of a site. A phone with a bad connection sends the same request twice, so a like must be **idempotent**: doing it
again changes nothing. That is why the user is in the URL and the method is `PUT`, not `POST`.

| Request | Answer |
| --- | --- |
| `PUT /pages/{page}/likes/{user}` | `201` when the like is new, `204` when it was there already. No body |
| `DELETE /pages/{page}/likes/{user}` | always `204`, also when there was no like |
| `GET /pages/{page}/likes` | `200` with `{"page": "home", "count": 2, "users": ["ada", "linus"]}`, the users in alphabetical order |

A page that nobody liked is not an error: it has a `count` of `0` and an empty list.

Write two classes. `Likes` is given as a record.

- `LikeService`, a `@Service` that keeps the likes in memory. Every request uses the same object, so use thread-safe collections: a `ConcurrentHashMap` from the page to a
  `ConcurrentSkipListSet` of users.
- `LikeController` gets the service in its **constructor** and only translates between HTTP and the service.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
