from api import create_app
from articles import ArticleStore
from fastapi.testclient import TestClient


def test_an_article_has_an_etag():
    response = TestClient(create_app(ArticleStore())).get("/articles/1")
    assert response.status_code == 200
    assert "ETag" in response.headers
