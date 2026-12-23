"""A toy internet for the resolver: a root, com and org, and a few zones."""

from resolver import Record, Reply

ROOT = "198.41.0.4"
COM = "192.5.6.30"
ORG = "199.19.56.1"
EXAMPLE = "192.0.2.53"
SHOP = "198.51.100.53"


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def _ns(zone, server, ttl):
    return Record(zone, "NS", ttl, server)


def _a(name, value, ttl):
    return Record(name, "A", ttl, value)


WWW = _a("www.example.com", "192.0.2.80", 300)
DELEGATIONS = {
    ROOT: [
        ("com", [_ns("com", "a.gtld.net", 172800)], [_a("a.gtld.net", COM, 172800)]),
        ("org", [_ns("org", "a.nic.org", 172800)], [_a("a.nic.org", ORG, 172800)]),
    ],
    COM: [
        ("example.com", [_ns("example.com", "ns1.example.com", 3600)], [_a("ns1.example.com", EXAMPLE, 3600)]),
        ("a-loop.com", [_ns("a-loop.com", "ns.b-loop.com", 3600)], []),
        ("b-loop.com", [_ns("b-loop.com", "ns.a-loop.com", 3600)], []),
    ],
    # shop.org is served by a name in another zone, so there is no glue.
    ORG: [("shop.org", [_ns("shop.org", "ns2.example.com", 3600)], [])],
}
ZONES = {
    COM: ("com", []),
    ORG: ("org", []),
    ROOT: ("", []),
    EXAMPLE: ("example.com", [
        WWW,
        _a("ns1.example.com", EXAMPLE, 3600),
        _a("ns2.example.com", SHOP, 3600),
        _a("mail.example.com", "192.0.2.25", 300),
        Record("example.com", "MX", 300, "10 mail.example.com"),
        Record("example.com", "MX", 60, "20 mail2.example.com"),
        Record("store.example.com", "CNAME", 120, "shop.org"),
        Record("blog.example.com", "CNAME", 120, "www.example.com"),
        Record("old.example.com", "CNAME", 120, "gone.example.com"),
        Record("ping.example.com", "CNAME", 120, "pong.example.com"),
        Record("pong.example.com", "CNAME", 120, "ping.example.com"),
    ]),
    SHOP: ("shop.org", [_a("shop.org", "198.51.100.10", 600)]),
}


class Internet:
    """`log` holds every query; `down` servers time out; `fixed` servers always say the same."""

    def __init__(self):
        self.log = []
        self.down = set()
        self.fixed = {}

    def query(self, server, name, rtype):
        self.log.append((server, name, rtype))
        if server in self.fixed:
            return self.fixed[server]
        if server in self.down or server not in ZONES:
            raise TimeoutError
        for zone, servers, glue in DELEGATIONS.get(server, []):
            if name == zone or name.endswith("." + zone):
                return Reply(authority=servers, additional=glue)
        zone, records = ZONES[server]
        if zone and name != zone and not name.endswith("." + zone):
            return Reply(rcode="REFUSED")
        mine = [record for record in records if record.name == name]
        found = [record for record in mine if record.type == rtype]
        alias = [record for record in mine if record.type == "CNAME"]
        if not found and alias:
            found = alias + ([WWW] if alias[0].value == WWW.name and rtype == "A" else [])
        if found:
            return Reply(answers=found)
        return Reply(rcode="NOERROR" if mine else "NXDOMAIN", negative_ttl=30)
