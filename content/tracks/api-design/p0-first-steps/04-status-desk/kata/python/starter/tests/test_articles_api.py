from articles_api import ArticlesApi
from http_messages import Method, Request, Response


def test_reads_an_article():
    api = ArticlesApi()
    api.seed(1, "Status codes")
    response = api.handle(Request(Method.GET, "/articles/1", token="reader"))
    assert response == Response(200, {"ETag": '"v1"'}, "Status codes")


def test_asks_for_credentials():
    response = ArticlesApi().handle(Request(Method.GET, "/articles"))
    assert response == Response(401, {"WWW-Authenticate": "Bearer"})
