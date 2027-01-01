import re

import pytest
from api import create_app
from documents import DocumentStore
from fastapi.testclient import TestClient

README = "/documents/readme"


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(DocumentStore()), raise_server_exceptions=False)


def create(client, title="Plan"):
    """The path and the ETag of a new document."""
    response = client.post("/documents", json={"title": title, "body": "first draft"})
    assert response.status_code == 201
    return response.headers["Location"], response.headers["ETag"]


def replace(client, path, if_match, title="Changed"):
    headers = {} if if_match is None else {"If-Match": if_match}
    return client.put(path, json={"title": title, "body": "edited"}, headers=headers)


def problem(response, status, kind):
    assert response.status_code == status, response.text
    assert response.headers["Content-Type"].startswith("application/problem+json")
    assert response.json()["type"] == f"https://api.dojo.example/problems/{kind}"


def test_a_read_carries_a_strong_etag_last_modified_and_a_revalidate_policy(client):
    response = client.get(README)
    assert response.status_code == 200
    assert re.fullmatch(r'"[^"]+"', response.headers["ETag"])
    assert response.headers["Last-Modified"] == "Wed, 01 Apr 2026 12:00:00 GMT"
    assert "no-cache" in response.headers["Cache-Control"]
    assert response.json()["title"] == "README"


def test_if_none_match_with_the_current_etag_is_a_304_without_a_body(client):
    first = client.get(README)
    again = client.get(README, headers={"If-None-Match": first.headers["ETag"]})
    assert (again.status_code, again.content) == (304, b"")
    for name in ("ETag", "Last-Modified", "Cache-Control"):
        assert again.headers[name] == first.headers[name]


def test_if_none_match_takes_lists_weak_tags_and_a_star(client):
    etag = client.get(README).headers["ETag"]
    for tags in (f'"nope", {etag}', f"W/{etag}", "*"):
        assert client.get(README, headers={"If-None-Match": tags}).status_code == 304, tags
    other = client.get(README, headers={"If-None-Match": '"nope"'})
    assert (other.status_code, other.json()["id"]) == (200, "readme")


def test_if_modified_since_works_when_there_is_no_if_none_match(client):
    same = "Wed, 01 Apr 2026 12:00:00 GMT"
    before = "Tue, 31 Mar 2026 12:00:00 GMT"
    assert client.get(README, headers={"If-Modified-Since": same}).status_code == 304
    assert client.get(README, headers={"If-Modified-Since": before}).status_code == 200
    both = {"If-Modified-Since": same, "If-None-Match": '"nope"'}
    assert client.get(README, headers=both).status_code == 200


def test_a_change_without_if_match_is_a_428_and_changes_nothing(client):
    path, _ = create(client)
    problem(replace(client, path, None), 428, "precondition-required")
    assert client.get(path).json()["title"] == "Plan"


def test_a_change_with_the_current_etag_succeeds_and_gets_a_new_etag(client):
    path, etag = create(client)
    changed = replace(client, path, etag, "Plan v2")
    assert (changed.status_code, changed.json()["title"]) == (200, "Plan v2")
    assert changed.headers["ETag"] != etag
    again = client.get(path, headers={"If-None-Match": etag})
    assert (again.status_code, again.headers["ETag"]) == (200, changed.headers["ETag"])


def test_the_second_of_two_editors_gets_a_412_instead_of_a_lost_update(client):
    path, _ = create(client)
    read_by_alice = client.get(path).headers["ETag"]
    read_by_bob = client.get(path).headers["ETag"]
    assert replace(client, path, read_by_alice, "Alice's edit").status_code == 200
    problem(replace(client, path, read_by_bob, "Bob's edit"), 412, "precondition-failed")
    assert client.get(path).json()["title"] == "Alice's edit"


def test_if_match_compares_strongly_and_accepts_a_list_and_a_star(client):
    path, etag = create(client)
    problem(replace(client, path, f"W/{etag}"), 412, "precondition-failed")
    assert replace(client, path, f'"other", {etag}').status_code == 200
    assert replace(client, path, "*").status_code == 200


def test_delete_needs_the_current_etag_too(client):
    path, etag = create(client)
    problem(client.delete(path), 428, "precondition-required")
    current = replace(client, path, etag).headers["ETag"]
    problem(client.delete(path, headers={"If-Match": etag}), 412, "precondition-failed")
    assert client.delete(path, headers={"If-Match": current}).status_code == 204
    problem(client.get(path), 404, "document-not-found")
