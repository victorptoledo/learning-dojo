"""Stage 1 contract: STRIDE per element over a data-flow diagram with trust boundaries."""

import pytest

from incident import open_threats, threats

MODEL = {
    "elements": {
        "browser": "external",
        "api": "process",
        "db": "store",
        "audit": "log",
        "worker": "process",
    },
    "boundaries": {"internet": ["browser"], "vpc": ["api", "db", "audit", "worker"]},
    "flows": [
        {"name": "login", "from": "browser", "to": "api"},
        {"name": "query", "from": "api", "to": "db"},
        {"name": "jobs", "from": "api", "to": "worker"},
    ],
}


def ids(found):
    return [t["id"] for t in found]


def test_each_element_gets_the_categories_of_its_kind():
    found = threats(MODEL)
    assert ids(found)[:2] == ["browser:S", "browser:R"]
    assert [t for t in ids(found) if t.startswith("api:")] == [
        "api:S",
        "api:T",
        "api:R",
        "api:I",
        "api:D",
        "api:E",
    ]
    assert [t for t in ids(found) if t.startswith("db:")] == ["db:T", "db:I", "db:D"]
    assert [t for t in ids(found) if t.startswith("audit:")] == [
        "audit:T",
        "audit:R",
        "audit:I",
        "audit:D",
    ]


def test_only_flows_that_cross_a_boundary_get_threats():
    found = ids(threats(MODEL))
    assert ["login:T", "login:I", "login:D"] == [
        t for t in found if t.startswith("login:")
    ]
    assert not [t for t in found if t.startswith(("query:", "jobs:"))]
    assert len(found) == 2 + 6 + 3 + 4 + 6 + 3


def test_threats_name_their_category():
    first = threats(MODEL)[0]
    assert first == {"id": "browser:S", "element": "browser", "category": "Spoofing"}
    categories = {t["category"] for t in threats(MODEL)}
    assert categories == {
        "Spoofing",
        "Tampering",
        "Repudiation",
        "Information disclosure",
        "Denial of service",
        "Elevation of privilege",
    }


def test_elements_outside_every_boundary_share_one_zone():
    model = {
        "elements": {"a": "process", "b": "process", "c": "process"},
        "boundaries": {"secure": ["c"]},
        "flows": [
            {"name": "ab", "from": "a", "to": "b"},
            {"name": "bc", "from": "b", "to": "c"},
        ],
    }
    assert [
        t for t in ids(threats(model)) if ":" in t and t.split(":")[0] in ("ab", "bc")
    ] == ["bc:T", "bc:I", "bc:D"]


def test_mistakes_in_the_model():
    with pytest.raises(ValueError, match="unknown kind"):
        threats({"elements": {"x": "database"}})
    with pytest.raises(ValueError, match="unknown element 'nowhere'"):
        threats(
            {
                "elements": {"a": "process"},
                "flows": [{"name": "f", "from": "a", "to": "nowhere"}],
            }
        )


def test_open_threats_are_those_without_a_mitigation():
    mitigations = {"browser:S": "MFA", "login:I": "TLS 1.3", "api:E": ""}
    remaining = ids(open_threats(MODEL, mitigations))
    assert "browser:S" not in remaining and "login:I" not in remaining
    assert "api:E" in remaining
    assert len(remaining) == len(threats(MODEL)) - 2
