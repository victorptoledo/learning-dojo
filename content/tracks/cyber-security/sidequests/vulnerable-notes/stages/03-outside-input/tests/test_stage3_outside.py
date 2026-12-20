"""Stage 3 contract: redirects stay on the site, files stay in their folder, previews stay on the internet."""

import pytest


@pytest.mark.parametrize("target", ["/notes", "/notes/3/page?x=1#top", "/"])
def test_login_redirects_to_a_path_of_the_site(world, target):
    response = world.client().post(
        "/login",
        json={"username": "alice", "password": "correct horse 1", "next": target},
    )
    assert response.headers["location"] == target


@pytest.mark.parametrize(
    "target",
    [
        "https://evil.example/login",
        "//evil.example",
        "/\\evil.example",
        "\\\\evil.example",
        "javascript:alert(1)",
        "notes",
        "/%0d%0aSet-Cookie:x=1".replace("%0d%0a", "\r\n"),
        "",
    ],
)
def test_login_never_redirects_off_the_site(world, target):
    response = world.client().post(
        "/login",
        json={"username": "alice", "password": "correct horse 1", "next": target},
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/"


def test_files_are_served_as_downloads(world):
    client = world.client()
    response = client.get("/files/report.txt")
    assert response.status_code == 200
    assert response.text == "quarterly report\n"
    assert response.headers["content-disposition"].startswith("attachment")
    assert client.get("/files/docs/guide.txt").text == "the guide\n"


@pytest.mark.parametrize(
    "name",
    [
        "../secret.txt",
        "docs/../../secret.txt",
        "..%2fsecret.txt",
        "docs/..%2F..%2Fsecret.txt",
        "%2e%2e/secret.txt",
        "docs",
        "nope.txt",
    ],
)
def test_files_outside_the_folder_do_not_exist(world, name):
    response = world.client().get("/files/" + name)
    assert response.status_code == 404, name
    assert "database password" not in response.text


def test_an_absolute_path_does_not_escape(world, tmp_path):
    response = world.client().get("/files/" + str(tmp_path / "secret.txt").lstrip("/"))
    assert response.status_code == 404
    response = world.client().get("/files//" + str(tmp_path / "secret.txt").lstrip("/"))
    assert "database password" not in response.text


def test_a_link_to_a_public_site_is_previewed(world):
    response = world.client().get(
        "/preview", params={"url": "https://example.org/page"}
    )
    assert response.json() == {"status": 200, "title": "Example Domain"}
    assert world.fetched == [("https://example.org/page", "93.184.215.14")]
    assert (
        world.client()
        .get("/preview", params={"url": "http://v6.example.org/"})
        .json()["title"]
        == "IPv6"
    )


@pytest.mark.parametrize(
    "url",
    [
        "http://intranet.example.org/admin",
        "http://metadata.example.org/latest/meta-data/",
        "http://localhost:8080/",
        "http://mapped.example.org/",
        "http://split.example.org/",
        "http://unknown.example.org/",
        "file:///etc/passwd",
        "gopher://example.org/",
        "http://example.org:22/",
        "http://user:pass@example.org/",
        "http://127.0.0.1/",
        "http://[::1]/",
    ],
)
def test_previews_never_reach_inside(world, url):
    response = world.client().get("/preview", params={"url": url})
    assert response.status_code == 400, url
    assert world.fetched == [], f"{url} must be refused before any fetch"


def test_previews_fetch_the_address_that_was_checked(world):
    world.client().get("/preview", params={"url": "http://example.org/"})
    assert world.fetched[0][1] == "93.184.215.14"


def test_redirects_are_not_followed(world):
    response = world.client().get(
        "/preview", params={"url": "http://moved.example.org/"}
    )
    assert response.status_code == 502
    assert len(world.fetched) == 1
