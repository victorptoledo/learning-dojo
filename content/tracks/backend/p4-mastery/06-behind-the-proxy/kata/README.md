# Behind the Proxy

The service is going to production behind a load balancer and an nginx reverse proxy, in
containers configured by environment variables. Two things go wrong at this step in almost
every team: configuration that fails one variable at a time (or leaks the database password
into the logs), and code that believes `X-Forwarded-For` from anybody, so rate limits and
audit logs record whatever address an attacker types. Write the three classes that get it
right. `ClientInfo(ip, scheme, host)` and `ConfigException(problems)` are given.

**`Cidr`**: an IPv4 network.

- `Cidr.parse("10.1.0.0/16")`; a bare address is a `/32`; host bits are cleared
  (`192.168.1.77/24` equals `192.168.1.0/24`). Anything else (prefix above 32, a missing
  octet, an octet above 255, IPv6, a name) throws `IllegalArgumentException`.
- `contains(ip)`: whether a dotted IPv4 address is in the network; `false` for anything that
  is not one.

**`Settings.fromEnv(env)`**: the twelve-factor configuration. A blank value counts as unset.

| Variable | Default | Rule | Problem |
| --- | --- | --- | --- |
| `PORT` | 8080 | an integer from 1 to 65535 | `PORT must be a number from 1 to 65535, got "x"` |
| `DATABASE_URL` | none | required; starts with `postgres://` or `postgresql://` | `DATABASE_URL is required` / `DATABASE_URL must be a postgres:// or postgresql:// URL` |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARN` or `ERROR`, any case, stored in upper case | `LOG_LEVEL must be one of DEBUG, INFO, WARN, ERROR, got "x"` |
| `TRUSTED_PROXIES` | none | comma-separated networks for `Cidr.parse`, trimmed, empty entries skipped | `TRUSTED_PROXIES has an invalid entry "x"` (one per bad entry) |
| `SHUTDOWN_GRACE_SECONDS` | 20 | an integer from 0 to 300, as a `Duration` | `SHUTDOWN_GRACE_SECONDS must be a number from 0 to 300, got "x"` |

`x` is the trimmed value. Check everything, then throw one `ConfigException` with **every**
problem, in the order of the table. `toString()` describes the settings with the database
password replaced by `***` (`postgres://shop:***@db:5432/shop`); a URL without a password is
shown as it is. The rest of its format is up to you.

**`Forwarding.resolve(remoteAddr, headers, trusted)`**: who really sent the request. Header
names are case-insensitive; a header can have several lines, and each line several
comma-separated values (trim them, skip empty ones).

- If `remoteAddr` (the address of the TCP connection) is **not** in a trusted network, the
  request came straight from the client: `ip` is `remoteAddr`, `scheme` is `http`, `host` is
  the `Host` header (or `null`), and every `X-Forwarded-*` header is ignored.
- Otherwise, take the `X-Forwarded-For` values in order, append `remoteAddr`, and walk from
  the **right**: the first address that is not trusted is the client. If all are trusted, the
  leftmost one is.
- The scheme is the last `X-Forwarded-Proto` value (the nearest proxy's) in lower case if it
  is `http` or `https`, else `http`. The host is the last `X-Forwarded-Host` value, or the
  `Host` header, or `null`.

There are 33 tests: 2 in `src/test/java/dojo/BehindTheProxyTest.java` and 31 hidden ones.
Run them with `mvn test`.
