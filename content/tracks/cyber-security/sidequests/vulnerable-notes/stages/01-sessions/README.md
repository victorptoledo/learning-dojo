Sessions are kept on the server, in `sessions`, keyed by a random id in the `sid` cookie. Four
holes:

| Hole | The attack | The fix |
| --- | --- | --- |
| **Session fixation** | The attacker plants a `sid` they know in the victim's browser; `login` keeps it, so after the victim logs in the attacker is logged in too | A new id from `secrets` at every login; drop the session the request came with |
| **Cookie flags** | Scripts read the cookie (XSS steals it), it travels over plain HTTP, other sites' requests carry it | `HttpOnly`, `Secure`, `SameSite=Lax` (or `Strict`), `Path=/` |
| **Logout** | `logout` only deletes the cookie in the browser: a stolen cookie keeps working | Delete the session on the server |
| **CSRF** | Another site makes the victim's browser post a note | `POST /notes` needs the header `X-CSRF-Token` equal to the session's token (from `GET /me`), compared with `hmac.compare_digest`, and an `Origin` header, when there is one, must be `https://notes.example`; otherwise `403` |

A JSON body already forces a cross-site form into a CORS preflight, and `SameSite=Lax` stops
most cross-site posts: why keep the token anyway? Think of older browsers, of a subdomain you do
not control, and of an endpoint someone later changes to accept forms.
