Three places where input points outside the app.

**Open redirect.** `POST /login` redirects to the `next` it is given, and the login page takes
`next` from its own link: a link to it with `next=https://evil.example` lands a freshly
logged-in user on a phishing page that looks like the next step. Redirect only
to a path of this site: it starts with one `/`, has no `//` or `\` at the start (browsers read
`/\evil.example` as another host), no control characters, and no host once parsed. Anything else
redirects to `/`.

**Path traversal.** `GET /files/{name}` joins `name` to the files folder, so
`../secret.txt` reads outside it. Resolve the full path (`Path.resolve()` follows `..` and links)
and serve it only if it is a file inside the resolved folder; otherwise `404`. Serve files as
downloads (`Content-Disposition: attachment`), so an uploaded `.html` is never rendered on the
site's origin.

**SSRF.** `GET /preview?url=` fetches a link to show its title. From the server, that link can
reach what the internet cannot: `http://10.0.0.5/admin`, `http://169.254.169.254/` (the cloud's
metadata service, with credentials), `localhost`. Before fetching:

- only `http` and `https`, no user or password in the URL, and only the default ports (80, 443);
- resolve the host with `resolve(host)`; **every** address must be public
  (`ipaddress` `is_global`, not multicast; an IPv4-mapped IPv6 address is checked as IPv4);
  none at all is refused too. All of these answer `400`, before any fetch;
- fetch with `fetch(url, ip)` **the address you checked**: resolving again at fetch time lets
  a DNS answer change in between (DNS rebinding);
- a redirect is not followed: answer `502`, because its target was never checked. Read at most
  100,000 bytes of the body.
