import pytest
from api import create_app
from articles import ArticleStore
from fastapi.testclient import TestClient


@pytest.fixture
def client() -> TestClient:
    """Every test starts from the two original articles."""
    return TestClient(create_app(ArticleStore()), raise_server_exceptions=False)


def put(client, id, title, **headers):
    sent = {name.replace("_", "-"): value for name, value in headers.items()}
    return client.put(f"/articles/{id}", json={"title": title, "body": "text"}, headers=sent)


def test_get_answers_json_with_an_etag_and_cache_control(client):
    response = client.get("/articles/1")
    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("application/json")
    assert response.headers["ETag"] == '"v1"'
    assert response.headers["Cache-Control"] == "max-age=60"
    assert response.json()["title"] == "Hello, HTTP"


def test_a_matching_if_none_match_is_304_without_a_body(client):
    same = client.get("/articles/2", headers={"If-None-Match": '"v1"'})
    assert (same.status_code, same.headers["ETag"], same.content) == (304, '"v1"', b"")
    other = client.get("/articles/2", headers={"If-None-Match": '"v0"'})
    assert other.status_code == 200


def test_head_gives_the_same_headers(client):
    # The real server drops the body of a HEAD response; the test client keeps it.
    response = client.head("/articles/1")
    assert (response.status_code, response.headers["ETag"]) == (200, '"v1"')
    assert response.headers["Cache-Control"] == "max-age=60"


def test_unknown_articles_are_404(client):
    assert client.get("/articles/99").status_code == 404
    assert put(client, 99, "t").status_code == 404
    assert client.get("/articles/1").status_code == 200


def test_put_creates_a_new_version_with_a_new_etag(client):
    saved = put(client, 1, "New")
    assert (saved.status_code, saved.headers["ETag"]) == (200, '"v2"')
    assert saved.json()["version"] == 2
    again = client.get("/articles/1", headers={"If-None-Match": '"v1"'})
    assert (again.status_code, again.json()["title"]) == (200, "New")


def test_put_with_a_stale_if_match_is_412_and_changes_nothing(client):
    assert put(client, 2, "Lost", If_Match='"v7"').status_code == 412
    assert client.get("/articles/2").json()["title"] == "Caching"
    assert put(client, 2, "Kept", If_Match='"v1"').status_code == 200


def test_methods_and_content_types_that_are_not_supported_say_so(client):
    deleted = client.delete("/articles/1")
    assert deleted.status_code == 405
    assert "GET" in deleted.headers["Allow"]
    text = client.put("/articles/1", content="title=x", headers={"Content-Type": "text/plain"})
    assert text.status_code == 415
    with_charset = client.put(
        "/articles/1",
        content='{"title": "New", "body": "text"}',
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    assert with_charset.status_code == 200
