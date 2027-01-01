import pytest
from api import create_app
from documents import DocumentStore
from fastapi.testclient import TestClient


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(DocumentStore()))


def test_a_document_comes_with_an_etag(client):
    response = client.get("/documents/readme")
    assert response.status_code == 200
    assert "ETag" in response.headers


def test_the_same_etag_back_is_a_304(client):
    etag = client.get("/documents/license").headers.get("ETag", "none")
    again = client.get("/documents/license", headers={"If-None-Match": etag})
    assert again.status_code == 304
