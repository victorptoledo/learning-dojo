Make it something that you could leave running. New arguments of `Proxy`: `handshake_timeout=10.0`, `idle=300.0`, `max_clients=100` and `log=None`.

- **Handshake:** from the connection to the complete request, a client has `handshake_timeout` seconds. Then it is closed.
- **Idle:** when no byte has moved in **either** direction for `idle` seconds, close both sides. A long download with nothing going up is not idle.
- **Clients:** with `max_clients` being served, a new one is closed at once.
- **`await stop(grace=0.0)`:** stop accepting, let the current clients finish for up to `grace` seconds, cut those that remain, and return when all is closed.
- **Log:** when a client ends, call `log(entry)` with a dict: `client` (its IP address), `user`, `host`, `port` (`None` while unknown), `result`, `sent` (bytes from the client to the destination), `received`, and `seconds` (a number, 3 decimals).

| `result` | |
| --- | --- |
| `ok` | both sides finished |
| `denied` / `failed` | the reply was `DENIED` / any other error code |
| `bad login` | wrong password, or no acceptable method |
| `bad request` | it left, or spoke something else, before a complete request |
| `timeout` | handshake or idle |
| `broken` | a connection broke during the relay |
| `busy` | too many clients |
| `stopped` | cut by `stop` |

`user` appears only after a correct password: a log with what people type in the wrong field is a list of passwords.

**Command line.** `main(argv=None) -> int`, so that this works (there is an example `rules.txt` in your folder):

```bash
python egress.py rules.txt --port 1080 --users users.txt --private 10.20.0.0/16 --grace 10
curl --proxy socks5h://ci:secret@127.0.0.1:1080 https://registry.npmjs.org/
```

- The users file has `name:password` lines (a password may contain `:`). `--private` can be repeated. Also `--host`, by default `127.0.0.1`.
- If a file cannot be read or is wrong, print `egress: ` and the error to the standard error, and return 1.
- Otherwise print `listening on 127.0.0.1:1080` to the standard error, and one JSON object per client to the standard output, as each one ends.
- SIGINT and SIGTERM stop it with `--grace` seconds (by default 10), and the result is 0.
