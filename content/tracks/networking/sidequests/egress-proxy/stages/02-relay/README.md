Write `Proxy(host="127.0.0.1", port=0, connect_timeout=5.0)` with asyncio. `await start()` listens (with port 0 the system chooses; `proxy.port` is the real one) and `await stop()` closes everything.

For each client: greeting, chosen method (here `NO_AUTH`; after `NO_METHOD`, close), request, connection to the destination, reply, and then copy bytes in both directions.

**The replies**

| Code | When |
| --- | --- |
| `OK` | connected; the address and port are the local ones of the **new** connection |
| `BAD_COMMAND` | the command is not 1 (CONNECT) |
| `BAD_ADDRESS` | from `parse_request` |
| `REFUSED` | the destination refused |
| `NO_HOST` | the name does not resolve, the host is unreachable, or `connect_timeout` seconds passed |
| `NO_NETWORK` | no route to the network |
| `FAILURE` | any other error |

After an error reply, close. A client that does not speak SOCKS5, or that leaves in the middle, is closed without a reply and without disturbing anybody.

**The relay** is where most homemade proxies fail:

- *Early data.* A client may send its first bytes together with the request. They belong to the destination.
- *Half-close.* "I have finished sending" (a FIN) is not "I am leaving". When one side ends, pass that end to the other (`write_eof`) and keep copying in the other direction until it ends too.
- *Backpressure.* A fast server and a slow client must not fill your memory: wait for `drain()` before you read more.
- *Errors.* If either connection breaks, close both.
