# Behind the Proxy (TypeScript)

The service is going to production behind a load balancer and an nginx reverse proxy, in
containers configured by environment variables. Two things go wrong at this step in almost
every team: configuration that fails one variable at a time (or leaks the database password
into the logs), and code that believes `X-Forwarded-For` from anybody, so rate limits and audit
logs record whatever address an attacker types. Write the three parts that get it right.
`ClientInfo` and `ConfigError` are given.

## 1. Networks: `cidr.ts`

- `Cidr.parse("10.1.0.0/16")` returns a `Cidr`, an IPv4 network that you write yourself
  (Node.js has no type for one); a bare address is a `/32`; host bits are cleared
  (`192.168.1.77/24` equals `192.168.1.0/24`). Anything else (a prefix above 32, a missing
  octet, an octet above 255, IPv6, a name) is a `RangeError`.
- `contains(ip)`: whether a dotted IPv4 address is in the network; `false` for anything that is
  not one.

> Tip: bitwise operators work on **signed** 32-bit numbers: `200 << 24` is negative. `>>> 0`
> makes a number unsigned again. And a shift by 32 does nothing.

## 2. Settings: `Settings.fromEnv(env)`

The twelve-factor configuration. A blank value counts as unset.

| Variable | Default | Rule | Problem |
| --- | --- | --- | --- |
| `PORT` | 8080 | a whole number from 1 to 65535 | `PORT must be a number from 1 to 65535, got "x"` |
| `DATABASE_URL` | none | required; starts with `postgres://` or `postgresql://` | `DATABASE_URL is required` / `DATABASE_URL must be a postgres:// or postgresql:// URL` |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARN` or `ERROR`, any case, stored in upper case | `LOG_LEVEL must be one of DEBUG, INFO, WARN, ERROR, got "x"` |
| `TRUSTED_PROXIES` | none | comma-separated networks (part 1), trimmed, empty entries skipped | `TRUSTED_PROXIES has an invalid entry "x"` (one per bad entry) |
| `SHUTDOWN_GRACE_SECONDS` | 20 | a whole number from 0 to 300 | `SHUTDOWN_GRACE_SECONDS must be a number from 0 to 300, got "x"` |

`x` is the trimmed value. Check everything, then throw one `ConfigError` with **every**
problem, in the order of the table.

`String(settings)` and `console.log(settings)` (which uses `util.inspect`) describe the
settings with the database password replaced by `***` (`postgres://shop:***@db:5432/shop`),
even if the password has an `@` in it; a URL without a password is shown as it is. The rest of
the format is up to you.

## 3. `resolve(remoteAddr, headers, trusted)`: who really sent the request

The headers are a `Headers` object, as in `fetch`: it ignores the case of the names, and joins
the lines of one header with commas. So each header has several comma-separated values (trim
them, skip empty ones).

- If `remoteAddr` (the address of the TCP connection) is **not** in a trusted network, the
  request came straight from the client: the IP is that address, the scheme is `http`, the host
  is the `Host` header (or `null`), and every `X-Forwarded-*` header is ignored.
- Otherwise, take the `X-Forwarded-For` values in order, append the remote address, and walk
  from the **right**: the first address that is not trusted is the client. If all are trusted,
  the leftmost one is.
- The scheme is the last `X-Forwarded-Proto` value (the nearest proxy's) in lower case if it is
  `http` or `https`, else `http`. The host is the last `X-Forwarded-Host` value, or the `Host`
  header.
