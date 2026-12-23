# DNS in Depth

"It is always DNS" is a joke with a reason: every connection starts with a name, the answers are cached
in places that you do not control, and the failures look like something else. In this lesson you learn what is behind
the joke, and in the next katas you build it.

## A tree with many owners

Names are read from the right: `www.example.com.` ends in the root (the final dot). The tree is cut into
**zones**, each managed by someone. A parent zone does not know what is in its child; it only **delegates**:

```text
.              root zone         "com is served by a.gtld-servers.net ..."
com.           Verisign          "example.com is served by ns1.example.com ..."
example.com.   you               "www is 192.0.2.80"
```

The delegation is a set of `NS` records. If a zone's name server lives inside the zone itself (`ns1.example.com`), the
parent must also give its address, or nobody could ever start: that is a **glue** record.

## Who asks whom

| Role | What it does | Examples |
| --- | --- | --- |
| **stub resolver** | in your system; asks one server and waits | `getaddrinfo`, systemd-resolved |
| **recursive resolver** | does the work, starting at the root, and caches | your provider, `1.1.1.1`, `8.8.8.8`, Unbound, the resolver of your VPC |
| **authoritative server** | owns the data of a zone; does not ask anyone | Route 53, Cloudflare DNS, BIND, NSD |

With an empty cache, `www.example.com` takes three questions: the root, `com` and `example.com`. In practice the
first two are nearly always cached.

## The records you will use

| Type | Contains | Remember |
| --- | --- | --- |
| `A`, `AAAA` | an IPv4 or IPv6 address | several of them share the load roughly |
| `CNAME` | another name | cannot live beside other records, so **not at the zone's apex** (`example.com`) |
| `MX` | mail servers, with priority | lower number first; must be a name with an address |
| `TXT` | text | SPF, DKIM, DMARC, proof of ownership |
| `NS`, `SOA` | the zone's servers; its serial and timers | every zone has them |
| `CAA` | which authorities may issue certificates | |
| `SRV` | host and port of a service | service discovery |
| `HTTPS`, `SVCB` | how to connect: protocols, ports, keys for ECH | lets a browser start with HTTP/3 |
| `PTR` | address to name, under `in-addr.arpa` | reverse lookups; mail servers check it |

For the apex, providers offer `ALIAS` or `ANAME`: they look up the target and answer with `A` records.

## Caching, the source of patience

Every record has a **TTL** in seconds, and a resolver may repeat the answer for that long. There is no
"propagation": nothing is being sent anywhere. Old copies are simply expiring.

So a change is planned **backwards**:

1. A day or more before (one old TTL), lower the TTL to 60–300.
2. Make the change. Leave the old destination working.
3. Check from several resolvers; wait at least one TTL.
4. Raise the TTL again.

"It does not exist" is cached too, for the time in the zone's `SOA` record. If you test a name *before* creating it, you may
have to wait for your own question to expire. Programs also cache: some keep an address until they restart.

## Three kinds of no

| Answer | Meaning | Think of |
| --- | --- | --- |
| `NXDOMAIN` | the name does not exist, for any type | a typing error, a missing record |
| `NOERROR`, 0 answers | the name exists, without this type | asking `AAAA` from an IPv4-only site |
| `SERVFAIL` | the resolver could not get a trustworthy answer | broken delegation, DNSSEC failure, dead name servers |

## Trust and privacy

- **DNSSEC** signs records, with a chain from the root key down through `DS` records at each parent. It proves that an
  answer is authentic; it does not hide it. The price is operational: expired signatures or a wrong `DS` make the
  whole zone `SERVFAIL` for validating resolvers. (The root changed its own key in October 2026, for the second time ever.)
- **DNS over TLS** and **DNS over HTTPS** encrypt the question between you and the resolver. The resolver still sees it.
- DNS normally uses UDP port 53. An answer that does not fit comes with the **TC** (truncated) bit, and the client
  asks again over **TCP** port 53. A firewall that only allows UDP breaks exactly the large answers.

## Inside a private network

Companies and clouds use **split-horizon** DNS: `db.internal` exists only inside, and `api.example.com` may have a
private address inside and a public one outside. In Kubernetes, a pod's `search` list and `ndots:5` try
`api.example.com.default.svc.cluster.local` and others first; a final dot (`api.example.com.`) avoids those extra questions.

## dig, step by step

```bash
dig www.example.com                     # ask my resolver: status, flags, TTL left
dig +short www.example.com AAAA         # only the data
dig www.example.com @1.1.1.1            # ask another resolver: is it only my cache?
dig +norecurse www.example.com @ns1.example.com    # ask the owner: is the source right?
dig +trace www.example.com              # walk from the root, without caches
dig -x 192.0.2.80                       # reverse
dig +cd www.example.com                 # skip DNSSEC checks: works now? then DNSSEC is the problem
```

In the answer, the `aa` flag means that it came from the owner, and a TTL that goes down each time you ask means that it came
from a cache. Remember that `dig` skips `/etc/hosts`; `getent hosts` sees what your programs see.

## Summary

- Zones delegate to children with NS records and glue; resolvers walk down and cache.
- A TTL is a promise about old answers: lower it before a change, not during it.
- NXDOMAIN, an empty answer and SERVFAIL are three different problems.
- DNSSEC gives authenticity, DoT and DoH privacy on the first stretch.
- Ask the owner, then the resolver, then the program, and see where the answers begin to differ.

## Further reading

- RFC 1034 and RFC 1035, the DNS concepts and the message format: <https://www.rfc-editor.org/rfc/rfc1034>
- RFC 9499, "DNS Terminology": <https://www.rfc-editor.org/rfc/rfc9499>
- RFC 9460, "Service Binding (SVCB and HTTPS records)": <https://www.rfc-editor.org/rfc/rfc9460>
- Julia Evans, posts about DNS: <https://jvns.ca/categories/dns/> and her playground: <https://messwithdns.net/>
- ICANN, "Root Zone KSK Rollover Completed" (2026): <https://www.icann.org/en/announcements/details/icann-reports-root-zone-ksk-rollover-completed-as-planned-15-10-2026-en>
