---
from: javascript
status: draft
concept: "Auth, data and debugging"
from_way: "Browser code: tokens in localStorage, fetch to an API, DevTools breakpoints in the page."
native_way: "Server code: hashed passwords, sessions in HttpOnly cookies, SQL through a pool, and the same DevTools attached to Node."
sensei_tip: "Tokens in localStorage can be stolen by any XSS; an HttpOnly cookie cannot be read by scripts at all."
---

| Browser habit | Server practice |
| --- | --- |
| token in `localStorage` | `HttpOnly; Secure; SameSite` cookie |
| trust client checks | verify on the server |
| DevTools on the page | DevTools via `chrome://inspect` |
| `console.log` | breakpoints, logpoints, `NODE_DEBUG` |
