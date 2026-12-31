import hashlib

import pytest

from parts import Part, look_alikes, read_lock, verify


def digest(content):
    return hashlib.sha256(content).hexdigest()


A, B = digest(b"a"), digest(b"b")


def test_reading():
    text = f"# made by a tool\n\nLeft_Pad==1.3.0 sha256:{A}\n  zoo.keeper==2   sha256:{B}  \n"
    assert read_lock(text) == {"left-pad": Part("1.3.0", A), "zoo-keeper": Part("2", B)}
    assert read_lock("") == {}


@pytest.mark.parametrize(
    "line",
    [
        "left-pad==1.3.0",
        f"left-pad>=1.3.0 sha256:{A}",
        f"left-pad==1.* sha256:{A}",
        f"left-pad==1.3. sha256:{A}",
        f"left-pad sha256:{A}",
        f"left-pad==1.3.0 sha256:{A[:-1]}",
        f"left-pad==1.3.0 sha256:{A.upper()}",
        f"left-pad==1.3.0 md5:{A}",
        f"left-pad==1.3.0 sha256:{A} extra",
        f"Zoo==1 sha256:{A}",
    ],
)
def test_lines_that_do_not_seal_anything(line):
    with pytest.raises(ValueError, match=r"^line 3: "):
        read_lock(f"zoo==2 sha256:{B}\n\n{line}\n")


LOCK = {"a": Part("1.0", A), "b": Part("2.0", B)}


def test_all_is_well():
    assert verify(LOCK, {"A": ("1.0", b"a"), "b": ("2.0", b"b")}) == []
    assert verify({}, {}) == []


def test_every_kind_of_problem():
    assert verify(LOCK, {"a": ("1.0", b"a!"), "c": ("1", b"")}) == [
        "a: the content was changed",
        "b: missing",
        "c: not in the lock file",
    ]
    assert verify(LOCK, {"a": ("1.0.1", b"evil"), "b": ("2.0", b"b")}) == ["a: version 1.0.1 instead of 1.0"]


def test_almost_famous():
    famous = ["requests", "Flask", "numpy"]
    names = ["reqeusts", "request", "rrequests", "requestz", "requests", "flask", "flaks", "nmupy", "pynum", "django"]
    assert look_alikes(names, famous) == [
        ("flaks", "flask"),
        ("nmupy", "numpy"),
        ("reqeusts", "requests"),
        ("request", "requests"),
        ("requestz", "requests"),
        ("rrequests", "requests"),
    ]


def test_not_everything_is_a_look_alike():
    assert look_alikes(["abcd"], ["badc", "abdcx", "dbca", "ab"]) == []
    assert look_alikes(["my_pkg"], ["my-pkg"]) == []
    assert look_alikes(["jax", "max"], ["max", "tax"]) == [("jax", "max"), ("jax", "tax")]
