from dataclasses import replace

import pytest

from cors import Policy, answer_headers, check

SHOP = "https://shop.example"
POLICY = Policy(
    frozenset({SHOP, "http://localhost:3000"}),
    methods=frozenset({"PUT", "GET", "DELETE"}),
    headers=frozenset({"x-trace", "content-type"}),
    credentials=True,
    max_age=300,
)
ONLY_VARY = {"Vary": "Origin"}


@pytest.mark.parametrize(
    "origin",
    [
        "https://shop.example.evil.example",
        "https://evilshop.example",
        "http://shop.example",
        "https://shop.example:8443",
        "https://shop.example/",
        "null",
        "",
        "*",
    ],
)
def test_almost_the_right_origin(origin):
    assert answer_headers("GET", {"Origin": origin}, POLICY) == ONLY_VARY


def test_no_origin():
    assert answer_headers("GET", {}, POLICY) == ONLY_VARY
    assert answer_headers("GET", {"Host": SHOP}, POLICY) == ONLY_VARY


def test_a_friend_with_cookies():
    expected = {
        "Vary": "Origin",
        "Access-Control-Allow-Origin": "http://localhost:3000",
        "Access-Control-Allow-Credentials": "true",
    }
    assert answer_headers("POST", {"ORIGIN": "http://localhost:3000"}, POLICY) == expected
    assert answer_headers("OPTIONS", {"origin": "http://localhost:3000"}, POLICY) == expected


def preflight(method, headers=None, policy=POLICY, origin=SHOP):
    asked = {"Origin": origin, "access-control-request-method": method}
    if headers is not None:
        asked["Access-Control-Request-Headers"] = headers
    return answer_headers("OPTIONS", asked, policy)


def test_a_good_preflight():
    expected = {
        "Vary": "Origin",
        "Access-Control-Allow-Origin": SHOP,
        "Access-Control-Allow-Credentials": "true",
        "Access-Control-Allow-Methods": "DELETE, GET, PUT",
        "Access-Control-Allow-Headers": "content-type, x-trace",
        "Access-Control-Max-Age": "300",
    }
    assert preflight("PUT", "Content-Type,X-Trace") == expected
    assert preflight("DELETE", " x-trace ") == expected
    assert preflight("GET") == expected
    assert "Access-Control-Allow-Headers" not in preflight("GET", policy=replace(POLICY, headers=frozenset()))


def test_a_preflight_that_wants_too_much():
    assert preflight("PATCH") == ONLY_VARY
    assert preflight("PUT", "content-type, x-admin") == ONLY_VARY
    assert preflight("PUT", origin="https://evil.example") == ONLY_VARY


def test_an_api_for_everybody():
    public = Policy(frozenset({"*"}))
    assert answer_headers("GET", {"Origin": "https://any.example"}, public) == {
        "Vary": "Origin",
        "Access-Control-Allow-Origin": "*",
    }
    assert answer_headers("GET", {}, public) == ONLY_VARY
    wrong = replace(public, credentials=True)
    assert answer_headers("GET", {"Origin": "https://any.example"}, wrong) == ONLY_VARY
    sandbox = Policy(frozenset({"null"}))
    assert answer_headers("GET", {"Origin": "null"}, sandbox) == ONLY_VARY


def test_policies_with_problems():
    assert check(POLICY) == []
    assert check(Policy(frozenset({"*"}))) == []
    origins = {"*", "null", "https://shop.example/", "shop.example", "https://*.shop.example", "ftp://a.example", SHOP, SHOP + "\n"}
    assert check(Policy(frozenset(origins), credentials=True)) == [
        '"*" with credentials',
        "not an origin: ftp://a.example",
        "not an origin: https://*.shop.example",
        "not an origin: https://shop.example\n",
        "not an origin: https://shop.example/",
        "null is not an origin",
        "not an origin: shop.example",
    ]
