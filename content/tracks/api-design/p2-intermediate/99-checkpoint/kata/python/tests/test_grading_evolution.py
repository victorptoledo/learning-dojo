import pytest
from api import create_app
from customers import CustomerStore
from fastapi.testclient import TestClient

DEPRECATION = "@1793491200"
SUNSET = "Tue, 01 Jun 2027 00:00:00 GMT"
GUIDE = '<https://api.dojo.example/docs/migrate-to-v2>; rel="deprecation"'


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(CustomerStore()), raise_server_exceptions=False)


def is_problem(response, status):
    assert response.status_code == status, response.text
    assert response.headers["Content-Type"].startswith("application/problem+json")


# The old client keeps working (the same contract as test_legacy_client_contract.py).


def test_v1_reads_keep_their_shape(client):
    assert client.get("/customers/1").json() == {
        "id": 1,
        "name": "Ada Lovelace",
        "email": "ada@example.com",
        "phone": "+44 20 7946 0001",
        "status": "ACTIVE",
    }
    linus = client.get("/customers/2").json()
    assert (linus["name"], linus["email"]) == ("Linus Torvalds", "linus@example.org")
    assert linus["status"] == "INACTIVE"
    assert client.get("/customers/3").json()["status"] == "INACTIVE"


def test_v1_signups_keep_working_and_ignore_fields_they_do_not_know(client):
    signup = {"name": "Alan Turing", "email": "alan@example.com", "nickname": "Prof"}
    response = client.post("/customers", json=signup)
    assert response.status_code == 201
    assert response.headers["Location"].endswith("/customers/4")
    alan = response.json()
    assert (alan["name"], alan["email"]) == ("Alan Turing", "alan@example.com")
    assert alan["status"] == "ACTIVE"
    is_problem(client.get("/customers/424242"), 404)


@pytest.mark.parametrize(
    "signup", [{"name": "", "email": "a@example.com"}, {"name": "A", "email": "not-an-email"}]
)
def test_v1_signups_are_still_validated(client, signup):
    is_problem(client.post("/customers", json=signup), 400)


def test_a_name_without_a_space_has_an_empty_family_name(client):
    response = client.post("/customers", json={"name": "Plato", "email": "p@example.com"})
    assert response.json()["name"] == "Plato"
    plato = client.get("/v2/customers/4").json()
    assert (plato["givenName"], plato["familyName"]) == ("Plato", "")


# Version 1 announces its end.


def test_v1_answers_are_deprecated_with_a_sunset_and_a_successor(client):
    signup = {"name": "Katherine Johnson", "email": "kj@example.com"}
    for response, id in (
        (client.get("/customers/1"), 1),
        (client.post("/customers", json=signup), 4),
    ):
        assert response.headers["Deprecation"] == DEPRECATION
        assert response.headers["Sunset"] == SUNSET
        assert f'</v2/customers/{id}>; rel="successor-version"' in response.headers["Link"]
        assert GUIDE in response.headers["Link"]


def test_v2_is_not_deprecated(client):
    response = client.get("/v2/customers/1")
    assert response.status_code == 200
    assert "Deprecation" not in response.headers
    assert "Sunset" not in response.headers


# Version 2.


def test_v2_serves_the_new_model(client):
    assert client.get("/v2/customers/2").json() == {
        "id": 2,
        "givenName": "Linus",
        "familyName": "Torvalds",
        "emails": ["linus@example.org", "lt@example.com"],
        "phoneNumber": "+358 9 0000 0002",
        "status": "INACTIVE",
        "country": "FI",
    }
    assert client.get("/v2/customers/3").json()["status"] == "SUSPENDED"
    is_problem(client.get("/v2/customers/424242"), 404)


HEDY = {
    "givenName": "Hedy",
    "familyName": "Lamarr",
    "emails": ["hedy@example.com"],
    "country": "AT",
}


def test_v2_signups_use_the_new_shape(client):
    response = client.post("/v2/customers", json=HEDY)
    assert response.status_code == 201
    assert response.headers["Location"].endswith("/v2/customers/4")
    assert response.json() == {"id": 4, **HEDY, "phoneNumber": None, "status": "ACTIVE"}


@pytest.mark.parametrize(
    "wrong",
    [
        {"country": None},
        {"country": "at"},
        {"country": "AUT"},
        {"emails": []},
        {"emails": ["hedy@example.com", "nope"]},
        {"givenName": " "},
        {"familyName": None},
    ],
)
def test_v2_signups_are_validated(client, wrong):
    is_problem(client.post("/v2/customers", json=HEDY | wrong), 400)


def test_one_customer_two_representations(client):
    margaret = {
        "givenName": "Margaret",
        "familyName": "Hamilton",
        "emails": ["margaret@example.com", "mh@example.org"],
        "country": "US",
    }
    assert client.post("/v2/customers", json=margaret).status_code == 201
    old = client.get("/customers/4").json()
    assert (old["name"], old["email"]) == ("Margaret Hamilton", "margaret@example.com")

    barbara = {"name": "Barbara Liskov", "email": "barbara@example.com", "phone": "+1 617"}
    assert client.post("/customers", json=barbara).status_code == 201
    assert client.get("/v2/customers/5").json() == {
        "id": 5,
        "givenName": "Barbara",
        "familyName": "Liskov",
        "emails": ["barbara@example.com"],
        "phoneNumber": "+1 617",
        "status": "ACTIVE",
        "country": None,
    }


def test_each_representation_has_its_own_etag_and_revalidates_with_304(client):
    def status(path, etag):
        return client.get(path, headers={"If-None-Match": etag}).status_code

    v1 = client.get("/customers/1").headers["ETag"]
    v2 = client.get("/v2/customers/1").headers["ETag"]
    assert v1 != v2
    assert (status("/customers/1", v1), status("/v2/customers/1", v2)) == (304, 304)
    assert (status("/customers/1", v2), status("/v2/customers/1", v1)) == (200, 200)
    assert "ETag" in client.post("/v2/customers", json=HEDY).headers
