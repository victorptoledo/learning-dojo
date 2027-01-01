import re
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest
from api import create_app
from fastapi.testclient import TestClient
from shortener import Shortener


@pytest.fixture
def client() -> TestClient:
    app = create_app(Shortener())
    return TestClient(app, follow_redirects=False, raise_server_exceptions=False)


def shorten(client, url=None, code=None):
    fields = {"url": url, "code": code}
    return client.post("/links", json={k: v for k, v in fields.items() if v is not None})


def test_a_custom_code_redirects_with_302_to_the_target(client):
    created = shorten(client, "https://example.com/docs?page=2", "docs-2")
    assert created.status_code == 201
    assert created.headers["Location"].endswith("/links/docs-2")
    assert created.json() == {
        "code": "docs-2",
        "url": "https://example.com/docs?page=2",
        "clicks": 0,
    }
    followed = client.get("/docs-2")
    assert followed.status_code == 302
    assert followed.headers["Location"] == "https://example.com/docs?page=2"


def test_generated_codes_are_seven_letters_or_digits_and_unique(client):
    codes = [shorten(client, f"https://example.com/{i}").json()["code"] for i in range(40)]
    assert all(re.fullmatch("[A-Za-z0-9]{7}", code) for code in codes), codes
    assert len(set(codes)) == 40


@pytest.mark.parametrize(
    "url",
    [
        "ftp://example.com/file",
        "/relative/path",
        "javascript:alert(1)",
        "not a url",
        "https://",
        "https://exam ple.com",
        "",
        None,
    ],
)
def test_only_absolute_http_and_https_urls_are_accepted(client, url):
    assert shorten(client, url).status_code == 400
    assert shorten(client, "http://example.com").status_code == 201


def test_custom_codes_must_be_valid_and_free(client):
    for code in ("ab", "has space", "x" * 21, "tab\tcode"):
        assert shorten(client, "https://example.com", code).status_code == 400, code
    assert shorten(client, "https://example.com", "taken-code").status_code == 201
    taken = shorten(client, "https://other.com", "taken-code")
    assert taken.status_code == 409
    assert taken.json()["detail"] == "code taken-code is taken"
    assert client.get("/links/taken-code").json()["url"].startswith("https://example.com")


def test_unknown_codes_are_404(client):
    for path in ("/nope-nope", "/links/nope-nope"):
        response = client.get(path)
        assert (response.status_code, response.json()["detail"]) == (404, "no link nope-nope")


def test_every_redirect_counts_one_click_even_concurrently(client):
    shorten(client, "https://example.com/hot", "hot-link")
    interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)  # switch threads as often as possible
    try:
        with ThreadPoolExecutor(8) as threads:
            answers = list(threads.map(lambda _: client.get("/hot-link"), range(100)))
    finally:
        sys.setswitchinterval(interval)
    assert {answer.status_code for answer in answers} == {302}
    assert client.get("/links/hot-link").json()["clicks"] == 100


def test_top_lists_the_most_clicked_first_and_ties_by_code(client):
    for code, clicks in {"top-d": 1, "top-a": 2, "top-b": 3, "top-c": 2}.items():
        shorten(client, f"https://example.com/{code}", code)
        for _ in range(clicks):
            client.get(f"/{code}")
    top = client.get("/links/top", params={"limit": 3}).json()
    assert [(link["code"], link["clicks"]) for link in top] == [
        ("top-b", 3),
        ("top-a", 2),
        ("top-c", 2),
    ]
    assert len(client.get("/links/top").json()) == 4


def test_a_limit_out_of_range_is_400(client):
    for limit in ("0", "-1", "101", "many"):
        response = client.get("/links/top", params={"limit": limit})
        assert response.status_code == 400, limit
