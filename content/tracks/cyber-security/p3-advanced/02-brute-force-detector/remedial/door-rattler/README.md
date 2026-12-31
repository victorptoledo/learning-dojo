# The Door Rattler

Practice for *Brute-Force Detector*. Before an attack comes a search: a scanner asks for `/wp-admin`, `/.env`, `/backup.zip` and a hundred more, and gets `404` almost every time. Write `rattle.sh LOG [MIN]`. `sample.log` is a web log:

```text
203.0.113.9 - - [14/Nov/2030:10:00:01 +0000] "GET /.env HTTP/1.1" 404 153 "-" "curl/8.9"
```

- For each address with at least `MIN` (default `5`) **different** paths that were answered with `404`, print one line: the address, the number of different paths and the number of all its `404`. Most different paths first, then by address (as text, `LC_ALL=C`).
- When one of these addresses **also** got a `200` for a path that begins with `/admin` or contains `/.`, add ` FOUND ` and the first such path of the log. That is the door that was open.
- The path is what is behind the method, without everything from the first `?` on.
- **The log is written by strangers.** The words behind the status can contain anything, also `" 404 `. So read the request between the **first** two `"` and the status right after them. Lines without such a request, for example `"-" 400`, are not counted. The path is printed only when it has nothing but letters, digits and `/._-`; otherwise print `(strange path)`.
- Exit status: `1` when at least one line was printed, `0` when all is quiet, `2` with a message on stderr when the file cannot be read or `MIN` is not a number above 0.

```text
203.0.113.9 6 7 FOUND /.git/config
```

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
