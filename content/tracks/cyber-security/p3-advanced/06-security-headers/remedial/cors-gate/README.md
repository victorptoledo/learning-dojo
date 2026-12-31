# The CORS Gate

Practice for *Security Headers Audit*. A browser does not let `evil.example` read the answers of your API, unless **you** allow it with a header. Many people get an error, copy the `Origin` header into the answer, and everything works, for the whole internet. Write `cors.py` with `answer_headers(method, headers, policy)`. It returns a dict with
the headers for the answer.

A `Policy` has `origins` (a set of allowed origins), `methods`, `headers` (a set of allowed request headers, in small letters), `credentials` (may cookies come along?) and `max_age`. The names of the request headers have no case.

- **Always** (with or without an origin): `Vary: Origin`. Otherwise a cache gives the answer for one website to another one.
- No `Origin`, or an origin that is not on the list: nothing more. An origin fits only as a **whole**: `https://shop.example.evil.example` and `http://shop.example` are not `https://shop.example`. The origin `null` never fits, even if somebody wrote it on the list.
- A good origin: `Access-Control-Allow-Origin` with this origin, and `Access-Control-Allow-Credentials: true` when the policy has `credentials`.
- A **preflight** is an `OPTIONS` request with `Access-Control-Request-Method`. For a good origin, it is allowed when the method is on the list and all names in `Access-Control-Request-Headers` (with commas) are, too. Then add `Access-Control-Allow-Methods` (sorted, with `, `), `Access-Control-Allow-Headers` (sorted, only when the
  policy has some) and `Access-Control-Max-Age`. When it is not allowed, return only `Vary`.

`check(policy)` returns a list with problems of a policy: `"*" with credentials`, when `*` is one of the origins and `credentials` is on; `null is not an origin` for `null`; and `not an origin: X` for everything else that is not exactly a scheme (`http` or `https`), a host and maybe a port, such as `https://shop.example/`. The order is by the
origin. With `*` and without credentials, every origin is good, and the answer is `Access-Control-Allow-Origin: *`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
