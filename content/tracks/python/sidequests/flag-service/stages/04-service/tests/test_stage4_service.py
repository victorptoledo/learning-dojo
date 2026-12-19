"""Stage 4 contract: the flags over HTTP, reloaded without a restart."""

import pytest
from fastapi.testclient import TestClient

from flagship.service import create_app

FLAGS = """
[flags.new-checkout]
variants = { on = true, off = false }
default = "off"

[[flags.new-checkout.rules]]
attribute = "age"
op = "at_least"
value = 65
variant = "on"

[[flags.new-checkout.rules]]
attribute = "user"
op = "equals"
value = "42"
variant = "on"

[flags.banner]
variants = { short = "Hi", long = "Hello there" }
default = "short"
"""

TOKEN = "s3cret-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}


@pytest.fixture
def flags_file(tmp_path):
    path = tmp_path / "flags.toml"
    path.write_text(FLAGS, encoding="utf-8")
    return path


@pytest.fixture
def client(flags_file):
    with TestClient(create_app(flags_file, admin_token=TOKEN)) as client:
        yield client


def test_one_flag_with_query_attributes(client):
    response = client.get("/flags/new-checkout", params={"age": "70"})
    assert response.status_code == 200
    assert response.json() == {"key": "new-checkout", "variant": "on", "value": True,
                               "reason": "rule 1"}
    assert client.get("/flags/new-checkout", params={"age": "6x"}).json()["reason"] == "default"


def test_the_user_stays_a_string(client):
    assert client.get("/flags/new-checkout", params={"user": "42"}).json()["reason"] == "rule 2"


def test_unknown_flags_are_404(client):
    response = client.get("/flags/nope")
    assert response.status_code == 404
    assert response.json() == {"detail": "unknown flag"}


def test_all_flags_sorted_by_key(client):
    response = client.get("/flags", params={"age": "80"})
    assert response.status_code == 200
    assert list(response.json()) == ["banner", "new-checkout"]
    assert response.json()["new-checkout"]["variant"] == "on"
    assert response.json()["banner"] == {"key": "banner", "variant": "short", "value": "Hi",
                                         "reason": "default"}


def test_config_has_an_etag(client):
    first = client.get("/config")
    assert first.status_code == 200
    assert first.json() == {"flags": ["banner", "new-checkout"]}
    etag = first.headers["ETag"]
    assert etag.startswith('"') and etag.endswith('"') and len(etag) == 18
    again = client.get("/config", headers={"If-None-Match": etag})
    assert again.status_code == 304
    assert again.headers["ETag"] == etag
    assert again.content == b""
    other = client.get("/config", headers={"If-None-Match": '"0000000000000000", ' + etag})
    assert other.status_code == 304
    assert client.get("/config", headers={"If-None-Match": '"stale"'}).status_code == 200


def test_reload_needs_the_token(client):
    assert client.post("/admin/reload").status_code == 401
    response = client.post("/admin/reload", headers={"Authorization": "Bearer wrong"})
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert client.post("/admin/reload", headers={"Authorization": TOKEN}).status_code == 401


def test_reload_picks_up_changes(client, flags_file):
    etag = client.get("/config").headers["ETag"]
    assert client.post("/admin/reload", headers=AUTH).json() == {"flags": 2, "changed": False}
    flags_file.write_text(FLAGS.replace('default = "short"', 'default = "long"'),
                          encoding="utf-8")
    assert client.get("/flags/banner").json()["variant"] == "short"  # not until a reload
    assert client.post("/admin/reload", headers=AUTH).json() == {"flags": 2, "changed": True}
    assert client.get("/flags/banner").json()["variant"] == "long"
    assert client.get("/config", headers={"If-None-Match": etag}).status_code == 200


def test_a_bad_reload_keeps_the_old_flags(client, flags_file):
    flags_file.write_text('[flags.banner]\nvariants = { a = 1 }\ndefault = "b"\n',
                          encoding="utf-8")
    response = client.post("/admin/reload", headers=AUTH)
    assert response.status_code == 422
    assert response.json() == {"detail": "invalid flags",
                               "problems": ["flags.banner.default: unknown variant 'b'"]}
    assert client.get("/flags/banner").json()["value"] == "Hi"
    flags_file.unlink()
    assert client.post("/admin/reload", headers=AUTH).status_code == 503
    assert client.get("/flags/new-checkout").status_code == 200


def test_the_app_refuses_bad_setups(tmp_path, flags_file):
    with pytest.raises(ValueError):
        create_app(flags_file, admin_token="")
    bad = tmp_path / "bad.toml"
    bad.write_text("[flags.x]\n", encoding="utf-8")
    with pytest.raises(Exception):
        with TestClient(create_app(bad, admin_token=TOKEN)):
            pass
