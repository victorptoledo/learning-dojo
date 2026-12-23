`Proxy` gets two more arguments: `policy=None` (everything is allowed, as before) and `resolve=None`.

**Rules.** `parse_rules(text) -> list[Rule]` reads one rule per line; `#` starts a comment.

```text
allow registry.npmjs.org 443
deny  secret.example.com *
allow *.example.com      443
allow 192.0.2.0/24       8000-8100  user=ci
```

- The host is a name, `*.` and a name (its subdomains at any depth, **not** the name itself), `*`, or an address or network, without bits beyond the prefix. A network only matches when the client asked for an **address** inside it, never a name. Upper and lower case are the same.
- The port is a number, a range or `*`. `user=` limits the rule to a user.
- A bad line is a `ValueError` that begins with `line N: `.

What `Rule` contains is up to you.

**`Policy(rules, users=None, private=())`**; `users` maps names to passwords, and `private` is a list of networks as text.

- `authenticate(user, password) -> bool`. Compare with `hmac.compare_digest`, so that the time does not tell how much was right.
- `allows(user, host, port) -> bool`: the first rule that matches decides, and without one the answer is **no**.
- `safe(address) -> bool`: the address is public (`is_global`, and not multicast), or inside one of the `private` networks. An IPv4 address dressed as IPv6 (`::ffff:10.0.0.1`) is judged as IPv4, here and in the rules.

**In the proxy**, with a policy:

1. If there are users, the method is `PASSWORD`: read the user and password, and answer version 1 and a 0 (accepted) or a 1 (then close). Without users the user is `None`.
2. If `allows` says no: `DENIED`, without resolving the name.
3. Resolve the host **once** with `await resolve(host, port)`, which returns a list of addresses as text, in order. The default uses the system (`loop.getaddrinfo`). If it fails (`OSError`) or takes more than `connect_timeout`: `NO_HOST`.
4. Try the *safe* addresses in order, and use the first that connects. If all fail, reply with the code of the last one. If none was safe: `DENIED`.

Steps 3 and 4 are the important ones. The owner of an allowed name can point it at `127.0.0.1` or at `169.254.169.254`, where clouds keep credentials: so the *address* is checked too. And if you check one answer of the DNS and then connect by *name*, the
second answer can be different (*DNS rebinding*): connect to the address that you checked.
