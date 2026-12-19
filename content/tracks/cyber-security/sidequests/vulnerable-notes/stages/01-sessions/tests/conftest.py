"""Fixtures of the Notes tests: an app with two users, a files folder, and a fake internet."""

import pytest
from app import ORIGIN, create_app
from fastapi.testclient import TestClient
from store import Store

PASSWORDS = {"alice": "correct horse 1", "bob": "battery staple 2"}

# The fake internet: what each host name resolves to, and what each address serves.
DNS = {
    "example.org": ["93.184.215.14"],
    "intranet.example.org": ["10.0.0.5"],
    "metadata.example.org": ["169.254.169.254"],
    "localhost": ["127.0.0.1"],
    "v6.example.org": ["2606:4700::6810:84e5"],
    "mapped.example.org": ["::ffff:127.0.0.1"],
    "split.example.org": ["93.184.215.14", "192.168.1.1"],
    "moved.example.org": ["93.184.215.20"],
}
PAGES = {
    "93.184.215.14": (
        200,
        {},
        b"<html><head><title> Example Domain </title></head></html>",
    ),
    "93.184.215.20": (
        301,
        {"location": "http://169.254.169.254/latest/meta-data/"},
        b"",
    ),
    "2606:4700::6810:84e5": (200, {}, b"<title>IPv6</title>"),
}
SECRET_PAGE = (200, {}, b"<title>internal admin</title>")


class World:
    """The app under test and what the fake network saw."""

    def __init__(self, tmp_path):
        self.store = Store()
        self.users = {
            name: self.store.add_user(name, pw) for name, pw in PASSWORDS.items()
        }
        self.files = tmp_path / "files"
        self.files.mkdir()
        (self.files / "report.txt").write_text("quarterly report\n")
        (self.files / "docs").mkdir()
        (self.files / "docs" / "guide.txt").write_text("the guide\n")
        (tmp_path / "secret.txt").write_text("database password\n")
        self.fetched = []
        self.now = 1_800_000_000
        self.secret = b"k" * 32
        self.app = create_app(
            self.store,
            files_dir=str(self.files),
            secret=self.secret,
            resolve=lambda host: DNS.get(host, []),
            fetch=self.fetch,
            clock=lambda: self.now,
        )

    def fetch(self, url, ip):
        self.fetched.append((url, ip))
        return PAGES.get(ip, SECRET_PAGE)

    def client(self):
        return TestClient(self.app, base_url=ORIGIN, follow_redirects=False)

    def logged_in(self, name="alice"):
        client = self.client()
        response = client.post(
            "/login", json={"username": name, "password": PASSWORDS[name]}
        )
        assert response.status_code == 303, response.text
        return client

    def csrf(self, client):
        return client.get("/me").json()["csrf"]


@pytest.fixture
def world(tmp_path):
    return World(tmp_path)
