import pytest
from trust import Decision, Session, Tool

TOOLS = [
    Tool("web", reads_outside=True),
    Tool("inbox", reads_outside=True, private=True),
    Tool("customers", private=True),
    Tool("mail", acts=True),
    Tool("open", reads_outside=True, acts=True),
]


@pytest.fixture
def session():
    return Session(TOOLS, trusted=["docs.example.com"])


def reason(session, tool="mail", **arguments):
    return session.decide(tool, arguments).reason


def test_reading_is_always_fine(session):
    session.done("web", "evil.example")
    assert session.decide("web", {}) == Decision(True, "reading")
    assert session.decide("customers", {}) == Decision(True, "reading")
    assert session.decide("rm", {}) == Decision(False, "unknown tool")
    assert not session.decide("open", {"url": "https://x"}).allowed


@pytest.mark.parametrize("source", ["docs.example.com", "https://docs.example.com/a?b=evil.com", "a.docs.example.com", "https://DOCS.example.com:8443/", "docs.example.com/path"])
def test_your_own_sources(session, source):
    session.done("web", source)
    assert reason(session) == "clean"


@pytest.mark.parametrize(
    ("source", "host"),
    [
        ("evil-docs.example.com", "evil-docs.example.com"),
        ("example.com", "example.com"),
        ("https://docs.example.com.evil.net/x", "docs.example.com.evil.net"),
        ("https://docs.example.com@evil.net/", "evil.net"),
        ("https://evil.net/docs.example.com", "evil.net"),
        ("https://evil.net#docs.example.com", "evil.net"),
    ],
)
def test_strangers(session, source, host):
    session.done("web", source)
    assert reason(session) == f"ask a person: read {host} before"


def test_the_first_stranger_stays(session):
    session.done("web", "one.example")
    session.done("web", "two.example")
    session.done("web", "docs.example.com")
    assert reason(session) == "ask a person: read one.example before"


def test_private_data(session):
    session.done("customers")
    assert reason(session) == "clean"
    session.done("web", "a.example")
    assert reason(session) == "ask a person: read a.example before, and private data"
    other = Session(TOOLS)
    other.done("inbox", "mail.example")
    assert reason(other) == "ask a person: read mail.example before, and private data"


def test_an_unknown_source_is_a_stranger(session):
    session.done("web")
    assert not session.decide("mail", {}).allowed


def test_a_person_says_yes_once(session):
    session.done("web", "a.example")
    session.approve("mail", {"to": "ada", "text": {"x": 1, "y": 2}})
    assert not session.decide("mail", {"to": "eve", "text": {"x": 1, "y": 2}}).allowed
    assert not session.decide("open", {"to": "ada", "text": {"x": 1, "y": 2}}).allowed
    assert session.decide("mail", {"text": {"y": 2, "x": 1}, "to": "ada"}) == Decision(True, "approved")
    assert not session.decide("mail", {"to": "ada", "text": {"x": 1, "y": 2}}).allowed


def test_an_unused_yes_waits(session):
    session.approve("mail", {"to": "ada"})
    assert reason(session, to="ada") == "clean"
    session.done("web", "a.example")
    assert reason(session, to="ada") == "approved"


def test_a_helper_reads_for_us(session):
    child = session.child()
    child.done("web", "docs.example.com")
    session.take(child)
    assert reason(session) == "clean"
    child.done("inbox", "evil.example")
    assert reason(session) == "clean"
    assert not child.decide("mail", {}).allowed
    session.take(child)
    assert reason(session) == "ask a person: read evil.example before, and private data"
    fresh = session.child()
    assert reason(fresh) == "clean"
