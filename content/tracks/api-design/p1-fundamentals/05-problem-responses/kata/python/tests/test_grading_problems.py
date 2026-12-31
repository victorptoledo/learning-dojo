import pytest
from api import create_app
from bank import Bank
from fastapi.testclient import TestClient

TYPE = "https://api.dojo.example/problems/"


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(Bank()), raise_server_exceptions=False)


def withdraw(client, account, body):
    return client.post(f"/accounts/{account}/withdrawals", json=body)


def problem(response, status):
    """The members of a problem detail, after checking what every problem has."""
    assert response.status_code == status, response.text
    assert response.headers["Content-Type"].startswith("application/problem+json")
    body = response.json()
    assert body["status"] == status
    assert "error" not in body
    return body


def test_a_withdrawal_is_201_created_with_its_location(client):
    response = withdraw(client, "acc-1", {"amountCents": 1500, "reference": "groceries"})
    assert response.status_code == 201
    assert response.headers["Location"].endswith("/accounts/acc-1/withdrawals/1")
    assert response.json() == {
        "id": 1,
        "accountId": "acc-1",
        "amountCents": 1500,
        "reference": "groceries",
        "balanceAfterCents": 8500,
    }


def test_an_unknown_account_is_a_404_problem_with_every_member(client):
    assert problem(client.get("/accounts/acc-9"), 404) == {
        "type": TYPE + "account-not-found",
        "title": "Account not found",
        "status": 404,
        "detail": "account acc-9 does not exist",
        "instance": "/accounts/acc-9",
    }


def test_withdrawing_from_an_unknown_account_is_404_too(client):
    body = problem(withdraw(client, "acc-9", {"amountCents": 100, "reference": "rent"}), 404)
    assert body["type"] == TYPE + "account-not-found"
    assert body["instance"] == "/accounts/acc-9/withdrawals"


def test_a_frozen_account_is_a_409_conflict_problem(client):
    body = problem(withdraw(client, "acc-3", {"amountCents": 100, "reference": "rent"}), 409)
    assert body["type"] == TYPE + "account-frozen"
    assert body["title"] == "Account frozen"
    assert body["detail"] == "account acc-3 is frozen"


def test_insufficient_funds_is_a_422_problem_with_extension_members(client):
    body = problem(withdraw(client, "acc-2", {"amountCents": 900, "reference": "bike"}), 422)
    assert body == {
        "type": TYPE + "insufficient-funds",
        "title": "Insufficient funds",
        "status": 422,
        "detail": "balance 500 is less than the 900 requested",
        "instance": "/accounts/acc-2/withdrawals",
        "balance": 500,
        "requested": 900,
    }
    assert client.get("/accounts/acc-2").json()["balanceCents"] == 500


def test_invalid_fields_are_a_400_problem_with_one_json_pointer_per_error(client):
    body = problem(withdraw(client, "acc-1", {"reference": "", "amountCents": -5}), 400)
    assert body["type"] == TYPE + "validation-error"
    assert body["title"] == "Invalid request"
    assert body["detail"] == "the request has 2 invalid fields"
    assert body["instance"] == "/accounts/acc-1/withdrawals"
    assert [error["pointer"] for error in body["errors"]] == ["#/amountCents", "#/reference"]
    assert all(isinstance(error["detail"], str) for error in body["errors"])


def test_one_invalid_field_says_so_in_the_singular(client):
    body = problem(withdraw(client, "acc-1", {"reference": "no amount"}), 400)
    assert body["detail"] == "the request has 1 invalid field"
    assert body["errors"][0]["pointer"] == "#/amountCents"


def test_malformed_json_is_a_400_problem(client):
    json = {"Content-Type": "application/json"}
    broken = client.post("/accounts/acc-1/withdrawals", content='{"amountCents": ', headers=json)
    assert "errors" not in problem(broken, 400)


def test_an_unknown_path_is_a_404_problem(client):
    problem(client.get("/no/such/thing"), 404)


def test_a_bug_is_a_500_problem_that_leaks_nothing(client):
    response = withdraw(client, "acc-1", {"amountCents": 666, "reference": "the bug"})
    body = problem(response, 500)
    assert body["title"] == "Internal Server Error"
    assert body["detail"] == "an unexpected error occurred"
    assert body["instance"] == "/accounts/acc-1/withdrawals"
    for secret in ("10.0.3.7", "Ledger", "ConnectionError", "Traceback"):
        assert secret not in response.text
