import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from api import create_app
from fastapi.testclient import TestClient
from tracker import Tracker

ISSUE = "/projects/DOJO/issues/1"


@pytest.fixture
def client() -> TestClient:
    """A tracker with an empty project DOJO."""
    client = TestClient(create_app(Tracker()), raise_server_exceptions=False)
    assert add_project(client, "DOJO").status_code == 201
    return client


def add_project(client, key, name="A project"):
    return client.post("/projects", json={"key": key, "name": name})


def add_issue(client, title="fix it", key="DOJO", **fields):
    return client.post(f"/projects/{key}/issues", json={"title": title, **fields})


def patch(client, path, if_match, changes):
    headers = {"Content-Type": "application/merge-patch+json"}
    if if_match is not None:
        headers["If-Match"] = if_match
    return client.patch(path, content=json.dumps(changes), headers=headers)


def test_issues_are_numbered_per_project(client):
    add_project(client, "BETA")
    first = add_issue(client)
    assert first.status_code == 201
    assert first.headers["Location"].endswith("/projects/DOJO/issues/1")
    assert first.json()["key"] == "DOJO-1"
    assert add_issue(client).json()["number"] == 2
    assert add_issue(client, key="BETA").json()["key"] == "BETA-1"


def test_projects_and_issues_are_validated(client):
    assert add_project(client, "lower").status_code == 400
    assert add_project(client, "OK", name=" ").status_code == 400
    assert add_project(client, "DOJO").status_code == 409
    assert add_issue(client, title=" ").status_code == 400
    assert add_issue(client, title="x" * 201).status_code == 400
    assert add_issue(client, key="NOPE").status_code == 404


def test_an_issue_has_its_version_as_etag(client):
    assert add_issue(client).headers["ETag"] == '"0"'
    read = client.get(ISSUE)
    assert (read.status_code, read.headers["ETag"]) == (200, '"0"')
    assert read.json()["status"] == "OPEN"
    missing = client.get("/projects/DOJO/issues/9")
    assert (missing.status_code, missing.json()["detail"]) == (404, "issue DOJO-9 not found")
    assert client.get("/projects/DOJO/issues/0").status_code == 404


def test_patch_needs_if_match_and_refuses_stale_versions(client):
    add_issue(client)
    assert patch(client, ISSUE, None, {"status": "DONE"}).status_code == 428
    changed = patch(client, ISSUE, '"0"', {"status": "IN_PROGRESS"})
    assert (changed.status_code, changed.headers["ETag"]) == (200, '"1"')
    assert changed.json()["status"] == "IN_PROGRESS"
    stale = patch(client, ISSUE, '"0"', {"status": "DONE"})
    assert stale.status_code == 412
    assert stale.json()["detail"] == "the issue changed; its version is now 1"
    assert patch(client, ISSUE, '"one"', {"status": "DONE"}).status_code == 412
    assert client.get(ISSUE).json()["status"] == "IN_PROGRESS"


def test_merge_patch_sets_present_fields_and_null_clears(client):
    add_issue(client, assignee="ada")
    patched = patch(client, ISSUE, '"0"', {"title": "patched"}).json()
    assert (patched["title"], patched["assignee"], patched["status"]) == ("patched", "ada", "OPEN")
    cleared = patch(client, ISSUE, '"1"', {"assignee": None})
    assert cleared.status_code == 200
    assert cleared.json().get("assignee") is None
    assert cleared.json()["title"] == "patched"


@pytest.mark.parametrize(
    "changes",
    [
        {"status": "LATER"},
        {"number": 7},
        {"title": ""},
        {"title": None},
        {"title": "kept out", "version": 3},
        ["title"],
    ],
)
def test_bad_patches_are_400_and_change_nothing(client, changes):
    add_issue(client)
    assert patch(client, ISSUE, '"0"', changes).status_code == 400
    read = client.get(ISSUE)
    assert (read.headers["ETag"], read.json()["title"]) == ('"0"', "fix it")


def test_lists_are_filtered_paginated_and_sorted_by_number(client):
    for title, assignee in ("a", "ada"), ("b", "linus"), ("c", "ada"), ("d", "ada"):
        add_issue(client, title, assignee=assignee)
    patch(client, "/projects/DOJO/issues/4", '"0"', {"status": "DONE"})
    filters = {"assignee": "ada", "status": "OPEN"}
    found = client.get("/projects/DOJO/issues", params=filters).json()
    assert found["total"] == 2
    assert [issue["key"] for issue in found["items"]] == ["DOJO-1", "DOJO-3"]
    second = client.get("/projects/DOJO/issues", params={"page": 1, "size": 3}).json()
    assert [issue["number"] for issue in second["items"]] == [4]
    assert (second["page"], second["size"], second["total"]) == (1, 3, 4)


def test_out_of_range_pages_and_unknown_filters_are_400(client):
    for name, value in ("size", "51"), ("size", "0"), ("page", "-1"), ("status", "SOMEDAY"):
        response = client.get("/projects/DOJO/issues", params={name: value})
        assert response.status_code == 400, (name, value)
    assert client.get("/projects/NOPE/issues").status_code == 404


def test_concurrent_requests_get_different_numbers_and_one_patch_wins(client):
    with ThreadPoolExecutor(8) as threads:
        created = list(threads.map(lambda _: add_issue(client).json()["number"], range(40)))
        answers = list(
            threads.map(
                lambda i: patch(client, ISSUE, '"0"', {"title": f"edit {i}"}).status_code,
                range(8),
            )
        )
    assert sorted(created) == list(range(1, 41))
    assert sorted(answers) == [200] + [412] * 7
