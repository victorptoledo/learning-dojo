"""The network of the tests: a web tier, an app tier and a data tier."""

from reach import Host, Network, Rule, Subnet

ANY = "0.0.0.0/0"
ALL = Rule(ANY, 0, 65535)


def cloud() -> Network:
    """A new, healthy network each time, so a test may change it."""
    return Network(
        subnets={
            "public": Subnet("10.0.1.0/24", {"10.0.0.0/16": "local", ANY: "internet"}, [ALL], [ALL]),
            "apps": Subnet("10.0.2.0/24", {"10.0.0.0/16": "local", ANY: "nat"}, [ALL], [ALL]),
            "data": Subnet(
                "10.0.3.0/24",
                {"10.0.0.0/16": "local"},
                [Rule("10.0.2.0/24", 5432, 5432), Rule("10.0.2.0/24", 22, 22)],
                [Rule("10.0.2.0/24", 1024, 65535)],
            ),
        },
        hosts={
            "web": Host("10.0.1.10", "198.51.100.10", [Rule(ANY, 443, 443)], [ALL], {443: "0.0.0.0"}),
            "app": Host("10.0.2.10", None, [Rule("10.0.1.0/24", 8080, 8080)], [ALL], {8080: "0.0.0.0"}),
            "worker": Host("10.0.2.11", None, [Rule("10.0.2.0/24", 9000, 9000)], [ALL], {9000: "0.0.0.0"}),
            "db": Host("10.0.3.10", None, [Rule("10.0.2.0/24", 5432, 5432)], [ALL], {5432: "0.0.0.0"}),
        },
    )
