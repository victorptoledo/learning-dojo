# Which Location?

Practice for *Behind the Proxy*. Everybody has once changed the nginx configuration, and the request still went to the old place. The reason is always the same: nginx does **not** take the first rule that fits. Write its real order down in `Locations(List<Location> locations)`.

A `Location` has a `Kind`, a `pattern` and a `target`:

| In nginx | `Kind` | Fits when |
| --- | --- | --- |
| `location = /login` | `EXACT` | the path is the same |
| `location /images/` | `PREFIX` | the path begins with the pattern |
| `location ^~ /static/` | `STRONG_PREFIX` | the same |
| `location ~ \.php$` | `REGEX` | the regular expression is **somewhere** in the path |
| `location ~* \.(png\|jpg)$` | `REGEX_ANY_CASE` | the same, without case |

`Optional<String> target(String url)` works like this:

1. The path is the URL without everything from the first `?` or `#` on.
2. An `EXACT` one that fits: it is the answer.
3. Remember the **longest** `PREFIX` or `STRONG_PREFIX` that fits. The order in the file does not matter here.
4. If this one is a `STRONG_PREFIX`, it is the answer. No regular expression is asked.
5. Otherwise the **first** regular expression in the file that fits (of both kinds) is the answer.
6. Otherwise the remembered prefix. Or empty.

- Before that, clean the path as nginx does: `//` becomes `/`, `/./` disappears, and `/a/../b` is `/b`. Otherwise `/static/../admin` gets past your rule for `/admin`. A path that goes above the root (`/../x`) has no location. A path that does not begin with `/` has none either.
- Compile the regular expressions **once**, in the constructor. The same pattern twice as `EXACT`, or twice as a prefix (strong or not): `IllegalArgumentException`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
