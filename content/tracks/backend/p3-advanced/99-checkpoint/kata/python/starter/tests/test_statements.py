import pytest
from database import Database
from fastapi.testclient import TestClient
from rate_provider import FakeRates
from wiring import build


@pytest.fixture
def database() -> Database:
    return Database()


@pytest.fixture
def client(database) -> TestClient:
    return TestClient(build(database, FakeRates()), headers={"X-User": "ada"})


def test_the_owner_reads_their_account(client, database):
    account = database.add_account("ada", "Main", "USD", 12345)
    response = client.get(f"/accounts/{account}")
    assert response.status_code == 200
    assert (response.json()["nickname"], response.json()["balanceCents"]) == ("Main", 12345)


def test_someone_else_gets_a_404(client, database):
    account = database.add_account("bob", "Savings", "USD", 100)
    assert client.get(f"/accounts/{account}").status_code == 404


def test_the_statement_is_newest_first(client, database):
    account = database.add_account("ada", "Main", "USD", 0)
    database.add_entry(account, "2026-11-01", "Salary", 300000)
    database.add_entry(account, "2026-11-03", "Coffee", -450)
    entries = client.get(f"/accounts/{account}/entries").json()
    assert [entry["description"] for entry in entries] == ["Coffee", "Salary"]
