import pytest
from articles_api import ArticlesApi
from http_messages import Method, Request, Response
from methods import is_idempotent, is_safe, may_retry

COLLECTION_ALLOW = "GET, HEAD, POST, OPTIONS"
ITEM_ALLOW = "GET, HEAD, PUT, PATCH, DELETE, OPTIONS"


@pytest.fixture
def api() -> ArticlesApi:
    api = ArticlesApi()
    api.seed(1, "Status codes")
    api.seed(2, "Idempotency")
    return api


def read(api: ArticlesApi, path: str) -> Response:
    return api.handle(Request(Method.GET, path, "reader"))


def write(
    api: ArticlesApi, method: Method, path: str, title: str | None = None, **more
) -> Response:
    return api.handle(Request(method, path, "writer", title, **more))


@pytest.mark.parametrize("method", Method)
def test_safe_and_idempotent_methods(method):
    assert is_safe(method) == (method in {"GET", "HEAD", "OPTIONS"})
    assert is_idempotent(method) == (method not in {"POST", "PATCH"})


def test_retries_need_idempotency_or_a_key():
    assert may_retry(Method.PUT, False)
    assert may_retry(Method.DELETE, False)
    assert not may_retry(Method.POST, False)
    assert may_retry(Method.POST, True)
    assert not may_retry(Method.PATCH, False)


@pytest.mark.parametrize(
    "path", ["/books", "/articles/", "/articles/abc", "/articles/0", "/articles/1/comments"]
)
def test_unknown_paths_are_404_before_anything_else(api, path):
    assert api.handle(Request(Method.GET, path)) == Response(404)


def test_missing_or_unknown_tokens_are_401_with_a_challenge(api):
    challenge = Response(401, {"WWW-Authenticate": "Bearer"})
    assert api.handle(Request(Method.GET, "/articles/1")) == challenge
    assert api.handle(Request(Method.DELETE, "/articles", "admin")) == challenge


def test_lists_ids_in_order_and_head_has_no_body(api):
    api.seed(10, "Caching")
    assert read(api, "/articles") == Response(200, {}, "1,2,10")
    assert api.handle(Request(Method.HEAD, "/articles", "reader")) == Response(200)


def test_an_item_has_an_etag_and_head_has_no_body(api):
    assert read(api, "/articles/2") == Response(200, {"ETag": '"v1"'}, "Idempotency")
    head = api.handle(Request(Method.HEAD, "/articles/2", "reader"))
    assert head == Response(200, {"ETag": '"v1"'})


def test_a_missing_item_is_404(api):
    assert read(api, "/articles/7") == Response(404)
    assert write(api, Method.PATCH, "/articles/7", "x") == Response(404)


def test_options_lists_the_methods(api):
    options = api.handle(Request(Method.OPTIONS, "/articles", "reader"))
    assert options == Response(204, {"Allow": COLLECTION_ALLOW})
    options = api.handle(Request(Method.OPTIONS, "/articles/9", "reader"))
    assert options == Response(204, {"Allow": ITEM_ALLOW})


def test_a_method_the_resource_does_not_support_is_405_with_allow(api):
    assert write(api, Method.DELETE, "/articles") == Response(405, {"Allow": COLLECTION_ALLOW})
    post = api.handle(Request(Method.POST, "/articles/1", "reader"))
    assert post == Response(405, {"Allow": ITEM_ALLOW})


def test_readers_may_not_write(api):
    assert api.handle(Request(Method.POST, "/articles", "reader", "New")) == Response(403)
    assert api.handle(Request(Method.DELETE, "/articles/1", "reader")) == Response(403)
    assert api.handle(Request(Method.DELETE, "/articles/99", "reader")) == Response(403)


def test_post_creates_with_location(api):
    created = write(api, Method.POST, "/articles", "  Pagination ")
    assert created == Response(201, {"Location": "/articles/3", "ETag": '"v1"'}, "Pagination")
    assert read(api, "/articles/3").body == "Pagination"


def test_post_is_not_idempotent(api):
    write(api, Method.POST, "/articles", "Pagination")
    assert write(api, Method.POST, "/articles", "PAGINATION").status == 409
    assert read(api, "/articles").body == "1,2,3"


def test_invalid_titles_are_422_and_create_nothing(api):
    for title in (None, "", "   ", "x" * 81):
        assert write(api, Method.POST, "/articles", title) == Response(422)
    assert write(api, Method.POST, "/articles", "x" * 80).status == 201
    assert read(api, "/articles").body == "1,2,3"


def test_put_replaces_and_bumps_the_version(api):
    replaced = Response(200, {"ETag": '"v2"'}, "Status codes, revised")
    assert write(api, Method.PUT, "/articles/1", "Status codes, revised") == replaced
    assert read(api, "/articles/1") == replaced


def test_put_on_a_missing_item_creates_it(api):
    created = write(api, Method.PUT, "/articles/40", "Webhooks")
    assert created == Response(201, {"Location": "/articles/40", "ETag": '"v1"'}, "Webhooks")
    created = write(api, Method.POST, "/articles", "Versioning")
    assert created.headers["Location"] == "/articles/41"


def test_deleted_ids_are_not_used_again(api):
    write(api, Method.DELETE, "/articles/2")
    assert write(api, Method.POST, "/articles", "New").headers["Location"] == "/articles/3"


def test_an_article_may_keep_its_own_title_but_not_take_another(api):
    assert write(api, Method.PATCH, "/articles/2", "idempotency").status == 200
    assert write(api, Method.PUT, "/articles/2", "Status Codes") == Response(409)
    assert write(api, Method.PUT, "/articles/2", " ") == Response(422)


def test_delete_is_204_then_404(api):
    assert write(api, Method.DELETE, "/articles/2") == Response(204)
    assert read(api, "/articles/2") == Response(404)
    assert write(api, Method.DELETE, "/articles/2") == Response(404)


def test_a_stale_if_match_is_412_and_changes_nothing(api):
    write(api, Method.PUT, "/articles/1", "Second version")
    stale = write(api, Method.PUT, "/articles/1", "Lost update", if_match='"v1"')
    assert stale == Response(412)
    assert read(api, "/articles/1").body == "Second version"
    fresh = write(api, Method.PATCH, "/articles/1", "Third version", if_match='"v2"')
    assert fresh == Response(200, {"ETag": '"v3"'}, "Third version")


def test_if_match_guards_deletes_and_creations(api):
    assert write(api, Method.DELETE, "/articles/1", if_match='"v9"') == Response(412)
    assert write(api, Method.PUT, "/articles/50", "New", if_match='"v1"') == Response(412)
    assert write(api, Method.PATCH, "/articles/50", "New", if_match='"v1"') == Response(404)
    assert write(api, Method.DELETE, "/articles/1", if_match='"v1"') == Response(204)
