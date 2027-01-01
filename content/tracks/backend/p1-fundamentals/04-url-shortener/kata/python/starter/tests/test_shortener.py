from api import create_app
from fastapi.testclient import TestClient
from shortener import Shortener


def test_a_short_link_redirects():
    client = TestClient(create_app(Shortener()), follow_redirects=False)
    created = client.post("/links", json={"url": "https://example.com"})
    assert created.status_code == 201
    assert client.get(f"/{created.json()['code']}").status_code == 302
