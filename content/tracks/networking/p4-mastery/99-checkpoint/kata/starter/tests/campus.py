"""An office and a small data centre joined by two core routers.

    laptop -- lan -- office ==(core1, core2)== dc -- servers -- web, db

The office prefers core1 and keeps a floating route through core2; so does dc. The two cores
are joined by the link core1-core2, for when one of them loses a side.
"""

from change import Config, Flow, Host, Router, Static

WEB = Flow("laptop", "web", 443)
DB = Flow("laptop", "db", 5432)
LOCAL = Flow("laptop", "printer", 9100)


def _core(name, office_side, dc_side, cross_side, office, dc, other_core):
    """Straight to each side, or through the other core when that link is down."""
    return Router(
        {f"office-{name}": office_side, f"{name}-dc": dc_side, "core1-core2": cross_side},
        [
            Static("10.1.0.0/24", office, 1), Static("10.1.0.0/24", other_core, 200),
            Static("10.2.0.0/24", dc, 1), Static("10.2.0.0/24", other_core, 200),
        ],
    )


def campus() -> Config:
    """A new configuration each time, so a test may change it."""
    return Config(
        routers={
            "office": Router(
                {"lan": "10.1.0.1/24", "office-core1": "10.0.1.1/30", "office-core2": "10.0.2.1/30"},
                [Static("0.0.0.0/0", "10.0.1.2", 1), Static("0.0.0.0/0", "10.0.2.2", 200)],
            ),
            "core1": _core("core1", "10.0.1.2/30", "10.0.3.1/30", "10.0.5.1/30", "10.0.1.1", "10.0.3.2", "10.0.5.2"),
            "core2": _core("core2", "10.0.2.2/30", "10.0.4.1/30", "10.0.5.2/30", "10.0.2.1", "10.0.4.2", "10.0.5.1"),
            "dc": Router(
                {"servers": "10.2.0.1/24", "core1-dc": "10.0.3.2/30", "core2-dc": "10.0.4.2/30"},
                [Static("0.0.0.0/0", "10.0.3.1", 1), Static("0.0.0.0/0", "10.0.4.1", 200)],
            ),
        },
        hosts={
            "laptop": Host("lan", "10.1.0.20/24", "10.1.0.1"),
            "printer": Host("lan", "10.1.0.30/24", "10.1.0.1"),
            "web": Host("servers", "10.2.0.10/24", "10.2.0.1"),
            "db": Host("servers", "10.2.0.11/24", "10.2.0.1"),
        },
    )
