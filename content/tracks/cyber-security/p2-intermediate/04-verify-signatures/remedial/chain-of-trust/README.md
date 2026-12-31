# Chain of Trust

Practice for *Verify Signatures*. Your browser does not know the key of every website. It knows a few **roots**. A root signs a certificate for somebody in the middle, and that one signs the certificate of the website. Write `Trust`, a small version of this check. `Certificate` and its `body()`, the bytes that are signed, are done.

`Trust(Map<String, PublicKey> roots)`, and `Optional<String> problem(List<Certificate> chain, String host, Instant now)`. The chain starts with the certificate of the website. The last one is signed by a root. The method returns the **first** problem in this order, or empty when all is well:

1. `the chain is empty`
2. for the website: `wrong host`, when `host` does not fit its `name`;
3. then for each certificate, from the website to the end:
   - `NAME is not valid now`: before `from`, or at `until` or later;
   - `NAME may not sign`, for every one except the first, when `mayIssue` is false. Without this check every owner of a small website could make a certificate for your bank;
   - `NAME comes from an unknown issuer`: the `issuer` must be the name of the **next** certificate, or for the last one the name of a root;
   - `NAME has a bad signature`: check it with the key of this issuer, with Ed25519. A signature that is broken in any way is bad, and never an exception.

About hosts: names have no case. `*.dojo.example` fits **one** part: `www.dojo.example`, but not `dojo.example` and not `a.b.dojo.example`. A `*` anywhere else is an ordinary letter that fits nothing.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
