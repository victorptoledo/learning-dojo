import pytest
from api import create_app
from catalog import ProductStore
from fastapi.testclient import TestClient

RAKE = {"name": "Rake", "category": "garden", "priceCents": 999}


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(ProductStore()), raise_server_exceptions=False)


def test_the_collection_lists_every_product_by_id(client):
    response = client.get("/products")
    assert response.status_code == 200
    assert [(p["id"], p["name"]) for p in response.json()] == [
        (1, "Kettle"),
        (2, "Toaster"),
        (3, "Desk lamp"),
    ]


def test_the_collection_is_filtered_with_a_query_parameter(client):
    response = client.get("/products", params={"category": "kitchen"})
    assert response.status_code == 200
    assert [p["name"] for p in response.json()] == ["Kettle", "Toaster"]
    nothing = client.get("/products", params={"category": "no-such-category"})
    assert (nothing.status_code, nothing.json()) == (200, [])


def test_one_product_is_read_by_its_id(client):
    response = client.get("/products/3")
    assert response.status_code == 200
    lamp = {"id": 3, "name": "Desk lamp", "category": "lighting", "priceCents": 1999}
    assert response.json() == lamp


def test_an_unknown_product_is_404_not_200_with_an_error_flag(client):
    assert client.get("/products/987654").status_code == 404


def test_creating_answers_201_with_the_location_of_the_new_resource(client):
    response = client.post("/products", json=RAKE)
    assert response.status_code == 201
    assert response.json() == {"id": 4, **RAKE}
    location = response.headers["Location"]
    assert location.startswith("http"), "the Location is an absolute URL"
    assert location.endswith("/products/4")
    assert client.get(location).json() == {"id": 4, **RAKE}


@pytest.mark.parametrize(
    "body",
    [
        {"name": "", "category": "garden", "priceCents": 1},
        {"name": "Rake", "category": "  ", "priceCents": 1},
        {"name": "Rake", "category": "garden", "priceCents": -1},
        {"name": "Rake", "category": "garden"},
        {},
    ],
)
def test_invalid_input_is_400_and_stores_nothing(client, body):
    assert client.post("/products", json=body).status_code == 400
    assert len(client.get("/products").json()) == 3


def test_put_replaces_the_whole_product(client):
    replacement = {"name": "Whistling kettle", "category": "tea", "priceCents": 1799}
    response = client.put("/products/1", json=replacement)
    assert (response.status_code, response.json()) == (200, {"id": 1, **replacement})
    assert client.get("/products/1").json()["name"] == "Whistling kettle"


def test_put_is_a_full_replacement_so_a_missing_field_is_400(client):
    assert client.put("/products/1", json={"name": "Whistling kettle"}).status_code == 400
    assert client.get("/products/1").json()["name"] == "Kettle"


def test_put_on_an_unknown_product_is_404_and_creates_nothing(client):
    assert client.put("/products/987654", json=RAKE).status_code == 404
    assert client.get("/products/987654").status_code == 404


def test_delete_answers_204_and_the_product_is_gone(client):
    response = client.delete("/products/2")
    assert (response.status_code, response.content) == (204, b"")
    assert client.get("/products/2").status_code == 404
    assert client.delete("/products/2").status_code == 404


def test_a_method_the_collection_does_not_support_is_405(client):
    assert client.delete("/products").status_code == 405


@pytest.mark.parametrize("path", ["/getProducts", "/createProduct", "/deleteProduct"])
def test_the_rpc_style_endpoints_are_gone(client, path):
    assert client.post(path, json=RAKE).status_code in (404, 405)
