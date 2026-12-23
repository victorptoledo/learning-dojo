Put it on the network. `Server(zones, host="127.0.0.1", port=0, idle=5.0)`:

- `start()` opens a UDP and a TCP socket on the **same** port and serves in background threads. With port 0, the system chooses one that is free in both. `stop()` closes them. `with Server(zones) as server:` does both, and `server.port` is the real port.
- Many clients at the same time: a TCP client that connects and says nothing must not stop the others.
- In TCP each message has its length in front, in 2 bytes, and a connection can carry several queries. Close it when the client is silent for `idle` seconds, when a message is cut short, and when `answer` returns `None`.
- `stats` is a `Counter` with `udp` and `tcp` (messages received), `ignored` (those with no answer) and each rcode sent.
- No message may stop the server. If your code fails with an unexpected exception, answer `SERVFAIL`.

And `main(argv=None) -> int`, so that `python dnsd.py example.com.zone` works:

- one or more zone files; the initial origin of each is the file name without its last suffix;
- `--host` (default `127.0.0.1`) and `--port` (default 5353);
- `--check` only reads the files and prints `example.com: 12 records` for each one, in order. The result is 0;
- for a file that cannot be read or is wrong, print `FILE: ERROR` to the standard error and return 1;
- otherwise print `serving on 127.0.0.1:5353` (at once: flush it) and serve until Ctrl+C, then return 0.

Then try it:

```bash
python dnsd.py example.com.zone &
dig @127.0.0.1 -p 5353 www.example.com
dig @127.0.0.1 -p 5353 +tcp nothing.example.com
```
