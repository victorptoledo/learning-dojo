# Is It Really You?

Practice for *SNI Router*. The server sends its certificates, and now the client decides whether to go on. The mathematics of the signature is only one of the checks. The famous mistakes were in the others. Write `verify.py`. A `Cert` has a `subject`, an `issuer`, `names` (host names), `not_before` and `not_after` (seconds), `is_ca` and `key`; `signed_by`
is the key that has made its signature.

**`matches(pattern, host) -> bool`** compares without case, and a final dot of the host does not count.

- `*.example.com` fits `www.example.com`, but not `example.com` and not `a.b.example.com`. The star is always the **complete** first part: `w*.example.com` fits nothing, not even itself as a host.
- A pattern with a star needs at least two parts after it: `*.com` fits nothing.
- An IP address (four numbers) never fits a pattern with a star.

**`check(chain, host, now, trusted) -> str`** returns the **first** problem, or `ok`. `chain` is what the server has sent, its own certificate first. `trusted` are the roots that your computer knows. In this order:

1. `no certificate`: the chain is empty.
2. `wrong name`: no name of the first certificate fits. The `subject` does not help: browsers ignore it.
3. Find the path: begin with the first certificate. Is one of the `trusted` roots its issuer? Then the path is complete. Otherwise, look for its issuer in the rest of the chain, in **any** order. An issuer has the `subject` that is the `issuer` of the other one, **and** its `key` is the `signed_by`. A certificate that is itself in `trusted` completes the path too.
   No issuer: `unknown issuer: R3` when a part is missing (servers often forget the one in the middle), or `self-signed` when the first certificate has signed itself. Never go in circles.
4. `not a CA: shop.example`: an issuer on the path, root included, has no `is_ca`. Otherwise everybody with a certificate could sign for the whole world.
5. `expired: R3` or `not valid yet: R3`, for each certificate of the path from the first one on, root included. It is valid from `not_before` to `not_after`, both included.

**`days_left(chain, now) -> int`**: whole days until one of the certificates in the chain ends, whichever is the first, rounded down, and negative when it is over. That is what your alarm should look at. An empty chain is a `ValueError`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
