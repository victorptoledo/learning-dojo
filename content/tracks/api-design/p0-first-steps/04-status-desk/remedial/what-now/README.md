# What Now?

Practice for *The Status Desk*. There you were the server. Now you are the client: an answer comes back, and your program must decide what to do. Write `Client.next(String method, int status, Map<String, String> headers)`. It returns an `Action(kind, detail)`.

| Status | `kind` | `detail` |
| --- | --- | --- |
| 200 to 299 | `DONE` | the `Location` for 201, otherwise `""` |
| 304 | `USE_COPY` | `""` |
| 301, 302, 303, 307, 308 **with** a `Location` | `FOLLOW` | the method for the next request, a space and the location |
| 401 | `LOG_IN` | `""` |
| 429 and 503 | `RETRY` | the seconds from `Retry-After`, or `1` when there is no such header or when it is not a whole number of 0 or more |
| 408, 500, 502 and 504 | `RETRY` with `1` when the method is **idempotent**, otherwise `ASK` | for `ASK`: `""` |
| everything else | `GIVE_UP` | `""` |

- The method for a redirect: 307 and 308 keep it. 303 always becomes `GET` (but `HEAD` stays `HEAD`). For 301 and 302, `POST` becomes `GET`, as all browsers do, and the others stay.
- Idempotent are `GET`, `HEAD`, `OPTIONS`, `TRACE`, `PUT` and `DELETE`. `POST` and `PATCH` are not: after a 504 nobody knows if the order was made, so `ASK` a person or the server before you send it again.
- With 429 and 503 the server says that it did **not** do the work, so every method may retry.
- Header names have no case: `retry-after` is the same as `Retry-After`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
